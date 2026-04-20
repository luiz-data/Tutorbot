---
name: tutorbot
description: Skill do TutorBot — chatbot RAG com streaming e detecção de escopo
---

# TutorBot Skill

## Fluxo de resposta rápida
1. scope_guard.py verifica se é Engenharia de Dados (< 1ms, sem API)
2. Se fora do escopo: retorna mensagem padrão imediatamente
3. Se dentro do escopo: busca RAG + Claude com streaming SSE

## Características dos PDFs
- livro_1.pdf: PT-BR, 544p, ~1.525 chunks, espaços normalizados
- livro_2.pdf: EN, 278p, ~699 chunks, 19 páginas sem texto ignoradas
- Total: ~2.224 chunks — indexação leva ~3-5 minutos

## Endpoints principais
- POST /chat → resposta completa JSON
- POST /chat/stream → resposta em streaming SSE (recomendado)
- POST /index → indexa os PDFs (executar uma vez)
- GET /health → status e total de chunks

## Como adicionar novos PDFs
1. Copie para data/pdfs/
2. POST /index — ChromaDB atualiza via upsert
