# TutorBot — Instruções para o Claude Code

## O que é este projeto
Chatbot educacional sobre Engenharia de Dados com RAG + streaming.
Stack: FastAPI + ChromaDB + Anthropic (Claude + Voyage).
PDFs: livro_1.pdf (PT, 544p, ~1.525 chunks) e livro_2.pdf (EN, 278p, ~699 chunks)

## Atenção aos PDFs
- livro_1.pdf: português, Google Translate, tem espaços duplos
- livro_2.pdf: inglês, texto limpo, 19 páginas sem texto
- pdf_loader.py DEVE normalizar: re.sub(r'  +', ' ', text)
- Claude DEVE traduzir trechos do livro_2 para português ao citar
- index_chunks() DEVE logar progresso a cada 100 chunks

## Decisões de performance
- Streaming: POST /chat/stream retorna SSE para resposta em tempo real
- Guard (3 estados): scope_guard.py classifica ANTES de chamar Claude:
  * IN_SCOPE → RAG + Claude normalmente
  * OUT_OF_SCOPE → mensagem padrão imediata (< 1ms, sem API)
  * NEEDS_CONTEXT → pede mais detalhes naturalmente (saudações, perguntas vagas)
- Contexto: máximo 3 chunks por consulta RAG (TOP_K_RESULTS=3 para velocidade)
- Histórico: máximo 20 mensagens com compactação automática

## Comandos principais
- Instalar: `poetry install`
- Servidor: `poetry run uvicorn tutorbot.main:app --reload`
- Testes: `pytest`
- Linting: `ruff check .`
- Corrigir: `ruff check . --fix && ruff format .`
- Indexar PDFs: `curl -X POST http://localhost:8000/index`
- Documentação: `mkdocs serve`

## Verificação obrigatória após cada alteração
Execute sempre: `ruff check . && pytest`
Ambos devem passar antes de continuar.

## Arquitetura
core/config.py              → configurações via pydantic-settings
models/session.py           → histórico em memória com compactação
rag/pdf_loader.py           → extração, limpeza e chunking
rag/vector_store.py         → ChromaDB + embeddings Voyage com fallback
services/scope_guard.py     → detecção rápida de perguntas fora do escopo
services/tutor_service.py   → orquestra guard + RAG + Claude + streaming
api/routes.py               → endpoints FastAPI incluindo /chat/stream
main.py                     → entrypoint

## Convenções obrigatórias
- Type hints em todas as funções
- Docstrings em todas as classes e métodos públicos
- Sem magic numbers — usar config.py
- Mocks obrigatórios nos testes (nunca chamar API real)
- Erros Anthropic: capturar anthropic.APIError
- PDF sem texto: logar warning e continuar
- ChromaDB vazio: retornar lista vazia, nunca lançar exceção
