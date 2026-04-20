# TutorBot — Chatbot de Engenharia de Dados

![Coverage](https://img.shields.io/badge/coverage-89%25-brightgreen)
![Python](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![Tests](https://img.shields.io/badge/tests-58%20passed-brightgreen)

Chatbot educacional com IA Generativa para suporte ao aprendizado de
**Engenharia de Dados**, baseado em dois livros técnicos indexados via RAG.

---

## Como funciona

```
PDFs → extração pypdf + limpeza → chunks (800 chars, 100 overlap)
Chunks → embeddings Google gemini-embedding-001 → ChromaDB (persistente)
Pergunta → guard de escopo local (< 1ms, sem API)
Se no escopo → busca semântica ChromaDB → 3 chunks relevantes
Prompt aumentado → Google Gemini 2.5 Flash → streaming SSE
Resposta em português com citação de livro e página
```

---

## Pré-requisitos

| Ferramenta | Versão | Como instalar |
|---|---|---|
| Python | 3.12.x | [pyenv](https://github.com/pyenv/pyenv) |
| Poetry | 2.x | `curl -sSL https://install.python-poetry.org \| python3 -` |
| Google AI Studio API Key | — | [aistudio.google.com](https://aistudio.google.com) → Get API Key |

---

## Passo a passo

### 1. Clone o repositório

```bash
git clone <url-do-repositorio>
cd Projeto_final
```

### 2. Configure o Python 3.12

```bash
pyenv install 3.12.7   # se ainda não tiver instalado
pyenv local 3.12.7
```

### 3. Instale as dependências

```bash
poetry install
```

### 4. Configure as variáveis de ambiente

```bash
cp .env.example .env
```

Abra o arquivo `.env` e adicione sua chave da API do Google:

```
GOOGLE_API_KEY=sua-chave-aqui
```

> Obtenha sua chave gratuita em [aistudio.google.com](https://aistudio.google.com) → **Get API key** → **Create API key in new project**.

### 5. Adicione os PDFs

Copie os dois livros para a pasta `data/pdfs/`:

```
data/
└── pdfs/
    ├── livro_1.pdf   ← Fundamentos de Engenharia de Dados (PT)
    └── livro_2.pdf   ← Deciphering Data Architectures (EN)
```

### 6. Inicie o servidor

```bash
poetry run uvicorn tutorbot.main:app --port 8000
```

O servidor estará disponível em `http://localhost:8000`.

### 7. Indexe os PDFs

Em outro terminal (ou aguarde o servidor iniciar), execute:

```bash
curl -X POST http://localhost:8000/index
```

> **Atenção:** a indexação processa ~2.700 chunks com embeddings do Google.
> O free tier tem limite de **1.000 requisições por dia** por chave.
> Se interrompida, basta executar o mesmo comando novamente — ela retoma de onde parou.
> Tempo estimado: 20–30 minutos na primeira execução.

Acompanhe o progresso nos logs do servidor:
```
INFO — Indexando 2708 chunks novos...
INFO — Progresso: 100/2708 chunks indexados (4%)
INFO — Progresso: 200/2708 chunks indexados (7%)
...
INFO — Indexação concluída: 2708 chunks no total.
```

Confirme que a indexação foi concluída:
```bash
curl http://localhost:8000/health
# {"status":"ok","indexed_chunks":2708,"model":"gemini-2.5-flash"}
```

### 8. Abra o frontend

Abra o arquivo `frontend/index.html` diretamente no navegador:

```bash
open frontend/index.html        # macOS
start frontend/index.html       # Windows
xdg-open frontend/index.html    # Linux
```

Ou acesse a documentação interativa da API:

```
http://localhost:8000/docs
```

---

## Usando o chatbot

- **Nova conversa** — clique no botão azul na sidebar
- **Perguntas sobre ED** — o bot responde com citações dos livros (ex: `livro_1.pdf, página 87`)
- **Streaming** — a resposta aparece em tempo real, palavra por palavra
- **Fora do escopo** — perguntas sobre outros temas recebem resposta imediata sem custo de API
- **Histórico** — conversas ficam salvas no navegador, mesmo após recarregar a página

---

## Diferenciais técnicos

**Guard de escopo (3 estados):** classifica perguntas localmente em < 1ms sem
chamar a API. Saudações e perguntas vagas recebem resposta educativa imediata.
Perguntas fora do tema retornam mensagem padrão instantaneamente.

**Streaming SSE:** `POST /chat/stream` entrega resposta token a token —
o usuário vê a resposta sendo construída em tempo real.

**RAG bilíngue:** dois livros (PT + EN) com tradução automática das citações
do livro_2 instruída via system prompt.

**Indexação incremental:** `POST /index` pula chunks já indexados — seguro
chamar múltiplas vezes sem reprocessar o que já existe.

---

## Comandos úteis

| Comando | Descrição |
|---|---|
| `poetry install` | Instala dependências |
| `poetry run uvicorn tutorbot.main:app --port 8000` | Inicia o servidor |
| `poetry run pytest` | Executa os 58 testes |
| `poetry run ruff check .` | Verifica linting |
| `poetry run ruff check . --fix && poetry run ruff format .` | Corrige formatação |

---

## Endpoints da API

| Endpoint | Método | Descrição |
|---|---|---|
| `/health` | GET | Status e total de chunks indexados |
| `/index` | POST | Indexa PDFs no ChromaDB (incremental) |
| `/chat` | POST | Resposta completa em JSON |
| `/chat/stream` | POST | Streaming SSE (recomendado) |
| `/sessions/{id}` | GET | Histórico da sessão |
| `/sessions/{id}` | DELETE | Remove sessão |

---

## Estrutura do projeto

```
src/tutorbot/
├── core/config.py          → configurações via pydantic-settings
├── models/session.py       → histórico em memória com compactação
├── rag/pdf_loader.py       → extração, limpeza e chunking dos PDFs
├── rag/vector_store.py     → ChromaDB + embeddings Google
├── services/scope_guard.py → detecção rápida de perguntas fora do escopo
├── services/tutor_service.py → orquestra guard + RAG + Gemini + streaming
├── api/routes.py           → endpoints FastAPI
└── main.py                 → entrypoint

frontend/
└── index.html              → interface web (HTML/CSS/JS, sem dependências)

tests/
├── unit/                   → testes unitários com mocks
└── integration/            → testes de integração via TestClient
```
