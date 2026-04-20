# TutorBot

Chatbot educacional sobre **Engenharia de Dados** com RAG + streaming.

## Stack

- FastAPI + Uvicorn
- ChromaDB (banco vetorial persistente)
- Anthropic Claude (`claude-sonnet-4-20250514`)
- Voyage AI (`voyage-3`) para embeddings
- SSE para streaming em tempo real

## Início rápido

```bash
poetry install
cp .env.example .env  # adicione ANTHROPIC_API_KEY
poetry run uvicorn tutorbot.main:app --reload
curl -X POST http://localhost:8000/index
```
