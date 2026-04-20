# TutorBot — Documentação da API

Base URL: `http://localhost:8000`

---

## GET /health

**Descrição:** Retorna o status da aplicação e o total de chunks indexados no ChromaDB.

**Request:**
```bash
curl http://localhost:8000/health
```

**Response (200):**
```json
{
  "status": "ok",
  "indexed_chunks": 2224,
  "model": "claude-sonnet-4-20250514"
}
```

---

## POST /index

**Descrição:** Carrega todos os PDFs do diretório configurado e os indexa no ChromaDB.
Executar uma vez antes de usar o chat. A indexação leva entre 3 e 5 minutos (~2.224 chunks).

**Request:**
```bash
curl -X POST http://localhost:8000/index
```

Com diretório customizado:
```bash
curl -X POST http://localhost:8000/index \
  -H "Content-Type: application/json" \
  -d '{"directory": "/caminho/para/pdfs"}'
```

**Response (200):**
```json
{
  "indexed_chunks": 2224,
  "message": "Indexed 2224 chunks successfully."
}
```

**Erros:**
- `404` — Diretório não encontrado ou sem PDFs.

---

## POST /chat

**Descrição:** Envia mensagem e recebe resposta completa em JSON.
O guard de escopo executa antes do Claude — respostas fora do tema são
imediatas (< 1ms, sem custo de API).

**Request:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "aluno-001", "message": "O que é ETL?"}'
```

**Response (200):**
```json
{
  "session_id": "aluno-001",
  "response": "ETL significa Extract, Transform, Load... (livro_1.pdf, página 87)",
  "message_count": 2
}
```

**Resposta fora do escopo (200, imediata):**
```json
{
  "session_id": "aluno-001",
  "response": "Essa pergunta está fora do meu escopo. Sou especializado em Engenharia de Dados...",
  "message_count": 0
}
```

**Erros:**
- `422` — Mensagem vazia ou maior que 2000 caracteres.

---

## POST /chat/stream

**Descrição:** Envia mensagem e recebe resposta em streaming SSE (Server-Sent Events).
Recomendado para interfaces que exibem a resposta em tempo real.
O guard de escopo executa antes — perguntas fora do tema retornam
mensagem padrão imediatamente sem chamar o Claude.

**Request:**
```bash
curl -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"session_id": "aluno-001", "message": "O que é ETL?"}' \
  --no-buffer
```

**Response SSE:**
```
data: ETL significa Extract, Transform, Load...

data:  (livro_1.pdf, página 87)

data: [DONE]
```

**Resposta fora do escopo (imediata):**
```
data: Essa pergunta está fora do meu escopo...

data: [DONE]
```

**Saudação (sem custo de API):**
```
data: Olá! Sou o TutorBot, seu assistente de Engenharia de Dados...

data: [DONE]
```

**Headers de resposta:**
```
Content-Type: text/event-stream
Cache-Control: no-cache
X-Accel-Buffering: no
```

**Erros:**
- `422` — Mensagem vazia ou maior que 2000 caracteres.

---

## GET /sessions/{session_id}

**Descrição:** Retorna detalhes de uma sessão existente, incluindo histórico de mensagens.

**Request:**
```bash
curl http://localhost:8000/sessions/aluno-001
```

**Response (200):**
```json
{
  "session_id": "aluno-001",
  "message_count": 4,
  "messages": [
    {"role": "user", "content": "O que é ETL?"},
    {"role": "assistant", "content": "ETL significa..."},
    {"role": "user", "content": "Pode dar um exemplo?"},
    {"role": "assistant", "content": "Claro! Um exemplo prático..."}
  ]
}
```

**Erros:**
- `404` — Sessão não encontrada.

---

## DELETE /sessions/{session_id}

**Descrição:** Remove uma sessão e limpa o histórico de conversa.

**Request:**
```bash
curl -X DELETE http://localhost:8000/sessions/aluno-001
```

**Response (200):**
```json
{
  "session_id": "aluno-001",
  "deleted": true
}
```

**Erros:**
- `404` — Sessão não encontrada.

---

## Tabela de códigos HTTP

| Situação | Status |
|---|---|
| Sucesso | 200 |
| Payload inválido (mensagem vazia, muito longa) | 422 |
| Sessão não encontrada | 404 |
| Diretório de PDFs não encontrado | 404 |
| Erro na API Anthropic | 502 |
| Erro interno | 500 |
