# Endpoints da API

## GET /health

Retorna o status da aplicação e o total de chunks indexados.

## POST /index

Indexa todos os PDFs em `data/pdfs/` no ChromaDB.

## POST /chat

Retorna resposta completa em JSON.

**Body:**
```json
{"session_id": "string", "message": "string"}
```

## POST /chat/stream

Retorna resposta em streaming SSE (Server-Sent Events).

**Body:**
```json
{"session_id": "string", "message": "string"}
```

**Eventos SSE:**
```
data: trecho da resposta...

data: [DONE]
```
