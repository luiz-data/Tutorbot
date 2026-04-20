# Configuração

Todas as configurações são lidas do arquivo `.env` (ou variáveis de ambiente).

| Variável | Padrão | Descrição |
|---|---|---|
| `ANTHROPIC_API_KEY` | — | Chave da API Anthropic (obrigatória) |
| `CLAUDE_MODEL` | `claude-sonnet-4-20250514` | Modelo Claude |
| `EMBEDDING_MODEL` | `voyage-3` | Modelo de embeddings Voyage |
| `CHROMA_PERSIST_DIR` | `./data/chroma` | Diretório de persistência do ChromaDB |
| `PDF_DATA_DIR` | `./data/pdfs` | Diretório dos PDFs |
| `CHUNK_SIZE` | `800` | Tamanho de cada chunk em caracteres |
| `CHUNK_OVERLAP` | `100` | Sobreposição entre chunks |
| `TOP_K_RESULTS` | `3` | Chunks retornados por consulta RAG |
| `SESSION_MAX_MESSAGES` | `20` | Mensagens antes da compactação |
