# Início Rápido

## Pré-requisitos

- Python 3.12.7 (via pyenv)
- Poetry

## Instalação

```bash
git clone <repo>
cd tutorbot
pyenv local 3.12.7
poetry install
cp .env.example .env
# Edite .env e adicione ANTHROPIC_API_KEY
```

## Executar

```bash
poetry run uvicorn tutorbot.main:app --reload
```

## Indexar PDFs

Copie `livro_1.pdf` e `livro_2.pdf` para `data/pdfs/` e execute:

```bash
curl -X POST http://localhost:8000/index
```

## Testar o chat

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "s1", "message": "O que é um pipeline de dados?"}'
```
