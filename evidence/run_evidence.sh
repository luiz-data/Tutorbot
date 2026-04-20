#!/usr/bin/env bash
# Roteiro de comandos para gerar evidências.
# Execute com o servidor rodando: poetry run uvicorn tutorbot.main:app --reload
# Capture screenshots após cada bloco de saída.

BASE="http://localhost:8000"
HDR='-H "Content-Type: application/json"'

echo "===== 01 — /docs (abrir no browser) ====="
echo "Acesse: $BASE/docs"
echo "Screenshot: 01_swagger_ui.png — deve mostrar 6 endpoints"

echo ""
echo "===== 02 — /health (após indexar) ====="
curl -s "$BASE/health" | python3 -m json.tool
echo "Screenshot: 02_health_response.png"

echo ""
echo "===== 03 — POST /index ====="
curl -s -X POST "$BASE/index" | python3 -m json.tool
echo "Screenshot: 03_index_response.png"

echo ""
echo "===== 04 — Fora do escopo (resposta imediata, sem API) ====="
curl -s -X POST "$BASE/chat" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"ev-01","message":"Qual a capital do Brasil?"}' \
  | python3 -m json.tool
echo "Screenshot: 04_chat_out_of_scope.png"

echo ""
echo "===== 05 — Chat citando livro_1.pdf ====="
curl -s -X POST "$BASE/chat" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"ev-02","message":"O que é um pipeline de dados?"}' \
  | python3 -m json.tool
echo "Screenshot: 05_chat_livro1.png"

echo ""
echo "===== 06 — Chat citando livro_2.pdf (em português) ====="
curl -s -X POST "$BASE/chat" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"ev-03","message":"O que é data lakehouse?"}' \
  | python3 -m json.tool
echo "Screenshot: 06_chat_livro2.png"

echo ""
echo "===== 07 — Streaming SSE ====="
curl -s -X POST "$BASE/chat/stream" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"ev-04","message":"Explique ETL com um exemplo prático"}' \
  --no-buffer
echo ""
echo "Screenshot: 07_chat_stream.png"

echo ""
echo "===== 08 — pytest com cobertura ====="
echo "Execute: poetry run pytest --cov=src/tutorbot --cov-report=term-missing"
echo "Screenshot: 08_test_coverage.png"
