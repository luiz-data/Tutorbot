"""Serviço principal: guard → RAG → Gemini (com streaming opcional)."""

import logging
from collections.abc import Generator

import google.generativeai as genai

from tutorbot.core.config import get_settings
from tutorbot.models.session import Session, SessionStore
from tutorbot.rag.vector_store import VectorStore
from tutorbot.services.scope_guard import get_guard_response

logger = logging.getLogger(__name__)
settings = get_settings()

SYSTEM_PROMPT = """
Você é o TutorBot, assistente educacional especializado em Engenharia de Dados.
Materiais de referência:
- livro_1.pdf: "Fundamentos de Engenharia de Dados" (Joe Reis & Matt Housley) — português
- livro_2.pdf: "Deciphering Data Architectures" (James Serra) — inglês

Regras:
1. Sempre responda em português do Brasil.
2. Cite obrigatoriamente nome do arquivo e página: "(livro_1.pdf, página 42)".
3. Traduza trechos do livro_2.pdf para português antes de apresentar.
4. Se não encontrar nos livros: "Não encontrei essa informação nos materiais,
   mas posso ajudar com outras dúvidas sobre Engenharia de Dados."
5. Para perguntas tangenciais (Python, SQL, Cloud): responda e complemente
   com os livros se houver conteúdo relevante.
6. Seja didático com exemplos práticos.
7. Respostas objetivas: vá direto ao ponto antes de detalhar.
"""

genai.configure(api_key=settings.google_api_key)


class TutorService:
    """Orquestra guard de escopo, RAG e geração com Gemini."""

    def __init__(
        self,
        vector_store: VectorStore | None = None,
        session_store: SessionStore | None = None,
    ) -> None:
        """Initialize with optional injected dependencies."""
        self._model = genai.GenerativeModel(
            model_name=settings.gemini_model,
            system_instruction=SYSTEM_PROMPT,
        )
        self._vector_store = vector_store or VectorStore()
        self._session_store = session_store or SessionStore()

    def chat(self, session_id: str, user_message: str) -> str:
        """Resposta completa (JSON). Guard executa antes de chamar Gemini.

        O guard pode retornar três tipos de resposta sem custo de API:
        - Fora do escopo: mensagem explicando o escopo do bot
        - Precisa de contexto: pede mais detalhes de forma natural
        - None: prossegue normalmente para RAG + Gemini
        """
        guard_response = get_guard_response(user_message)
        if guard_response is not None:
            return guard_response

        session = self._session_store.get_or_create(session_id)
        context = self._vector_store.search(user_message)
        augmented = self._build_prompt(user_message, context)
        session.add_message(role="user", content=augmented)

        response_text = self._call_gemini(session)

        session.messages[-1].content = user_message
        session.add_message(role="assistant", content=response_text)
        return response_text

    def chat_stream(
        self, session_id: str, user_message: str
    ) -> Generator[str, None, None]:
        """Resposta em streaming SSE. Guard executa antes do stream.

        Se o guard retornar uma resposta (fora de escopo ou pedido de
        contexto), ela é yielded imediatamente sem abrir stream com Gemini.

        Yields:
            Chunks de texto conforme o Gemini gera a resposta,
            ou resposta completa do guard se aplicável.
        """
        guard_response = get_guard_response(user_message)
        if guard_response is not None:
            yield guard_response
            return

        session = self._session_store.get_or_create(session_id)
        context = self._vector_store.search(user_message)
        augmented = self._build_prompt(user_message, context)
        session.add_message(role="user", content=augmented)

        full_response: list[str] = []
        try:
            history = self._trim_history(session)
            chat = self._model.start_chat(history=history[:-1])
            last_msg = history[-1]["parts"][0]["text"] if history else augmented

            response = chat.send_message(last_msg, stream=True)
            for chunk in response:
                text = chunk.text
                if text:
                    full_response.append(text)
                    yield text

        except Exception as e:
            raise RuntimeError(f"Erro ao chamar Gemini: {e}") from e

        finally:
            session.messages[-1].content = user_message
            session.add_message(role="assistant", content="".join(full_response))

    def _build_prompt(self, user_message: str, context: list[dict]) -> str:
        """Monta prompt aumentado com contexto RAG."""
        if not context:
            return user_message

        parts = []
        for i, chunk in enumerate(context, 1):
            parts.append(
                f"[Trecho {i} — {chunk['source']}, página {chunk['page']}]\n"
                f"{chunk['text']}\n\n"
            )

        return f"Contexto dos livros:\n\n{''.join(parts)}" f"Pergunta: {user_message}"

    def _trim_history(self, session: Session) -> list[dict]:
        """Retorna histórico compactado no formato Gemini."""
        messages = session.messages
        if len(messages) > settings.session_max_messages:
            messages = messages[:2] + messages[-(settings.session_max_messages - 2) :]
        return [
            {
                "role": "user" if m.role == "user" else "model",
                "parts": [{"text": m.content}],
            }
            for m in messages
        ]

    def _call_gemini(self, session: Session) -> str:
        """Chama Gemini e retorna resposta completa."""
        try:
            history = self._trim_history(session)
            chat = self._model.start_chat(history=history[:-1])
            last_msg = history[-1]["parts"][0]["text"] if history else ""
            response = chat.send_message(last_msg)
            return response.text
        except Exception as e:
            raise RuntimeError(f"Erro ao chamar Gemini: {e}") from e
