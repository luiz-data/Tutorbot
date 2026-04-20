# TutorBot — Plano de Implementação

## Visão Geral

Chatbot educacional sobre Engenharia de Dados com RAG + streaming.
Diferencial técnico: guard de escopo de 3 estados (IN_SCOPE / OUT_OF_SCOPE / NEEDS_CONTEXT)
que classifica perguntas localmente em < 1ms antes de qualquer chamada ao Claude.

---

## Épico 1 — Infraestrutura e configuração ✅

- [x] Estrutura de diretórios (`src/`, `tests/`, `docs/`, `data/`)
- [x] `pyproject.toml` com dependências fixadas
- [x] `core/config.py` com pydantic-settings
- [x] Python 3.12.7 via pyenv
- [x] Poetry com `.venv` in-project
- [x] `.env.example`, `.gitignore`, `CLAUDE.md`

---

## Épico 2 — RAG (Retrieval-Augmented Generation) ✅

- [x] `rag/pdf_loader.py` — classe `PDFLoader`
  - Extração de texto com `pypdf`
  - Normalização de espaços duplos (`re.sub(r"  +", " ", text)`)
  - Chunking com metadados (source, page, chunk_id)
  - Páginas sem texto geram `logger.warning` e continuam
  - PDFs corrompidos geram `logger.error` e são pulados

- [x] `rag/vector_store.py` — classe `VectorStore`
  - ChromaDB persistente em `data/chroma/`
  - Embeddings via Anthropic beta (primário) → Voyage AI (fallback)
  - Indexação em lotes de 50 chunks
  - Log de progresso a cada 100 chunks indexados
  - `.search()` retorna lista de dicts com text, source, page
  - ChromaDB vazio retorna `[]`, nunca lança exceção

---

## Épico 3 — Guard de Escopo + Serviço + Streaming ✅

- [x] `services/scope_guard.py` — DIFERENCIAL TÉCNICO
  - Executa localmente sem chamada de API (< 1ms)
  - 3 estados: IN_SCOPE, OUT_OF_SCOPE, NEEDS_CONTEXT
  - 5 camadas de verificação (saudações, confirmações, vagos, fora do escopo, dentro do escopo)
  - Constantes nomeadas para padrões (não índices em tuplas)
  - `check_scope()`, `get_guard_response()`, `is_in_scope()`

- [x] `services/tutor_service.py`
  - Guard verifica ANTES de chamar o Claude
  - RAG: busca 3 chunks relevantes via VectorStore
  - System prompt instrui Claude a traduzir livro_2 e citar páginas
  - `chat()` retorna resposta completa (JSON)
  - `chat_stream()` retorna Generator[str] para SSE
  - Histórico com compactação automática (20 mensagens)

- [x] `models/session.py` — `Message`, `Session`, `SessionStore`
  - Histórico em memória com timestamp
  - `_compact()` preserva 2 primeiras + (max - 2) mais recentes

---

## Épico 4 — API FastAPI ✅

- [x] `api/schemas.py` — 8 schemas com validação de tamanho
- [x] `api/routes.py` — 6 endpoints
  - `GET /health`
  - `POST /index`
  - `POST /chat`
  - `POST /chat/stream` ← streaming SSE
  - `GET /sessions/{session_id}`
  - `DELETE /sessions/{session_id}`
- [x] `main.py` com CORS middleware

---

## Épico 5 — Testes ✅

- [x] 30+ casos de teste
- [x] Cobertura ≥ 85%
- [x] Mocks obrigatórios (sem chamadas reais a APIs)
- [x] `test_scope_guard.py` — 20 casos (guard, padrões, helpers)
- [x] `test_pdf_loader.py` — 7 casos
- [x] `test_vector_store.py` — 6 casos
- [x] `test_tutor_service.py` — 7 casos
- [x] `test_routes.py` — 10 casos de integração

---

## Épico 6 — Documentação ✅

- [x] `CLAUDE.md` — instruções para Claude Code
- [x] `SPEC.md` — decisões da entrevista
- [x] `doc_api.md` — documentação dos 6 endpoints
- [x] `docs/` com MkDocs Material
- [x] `README.md`

---

## Diferenciais Técnicos

1. **Guard de escopo (3 estados)**: classifica perguntas localmente antes do Claude,
   evitando latência e custo de API para perguntas fora do tema.

2. **Streaming SSE**: `POST /chat/stream` entrega resposta token a token via
   Server-Sent Events, com guard integrado.

3. **Fallback de embeddings**: tenta Anthropic beta, cai para Voyage AI automaticamente.

4. **Compactação de histórico**: sessões preservam contexto sem crescimento ilimitado.
