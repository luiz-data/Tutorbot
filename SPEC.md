# TutorBot — Especificação do Projeto (SPEC.md)

Gerado em: 2026-04-20
Fase: 1 — Entendimento e Especificação

---

## 1. Objetivo do Projeto

Chatbot educacional com IA Generativa para suporte ao aprendizado de **Engenharia de Dados**, com base em dois livros técnicos indexados via RAG (Retrieval-Augmented Generation).

Avaliado como desafio final de curso de IA Generativa.

---

## 2. Materiais de Referência

| Arquivo       | Título                                          | Idioma               | Páginas | Chunks estimados |
|---------------|-------------------------------------------------|----------------------|---------|------------------|
| livro_1.pdf   | Fundamentos de Engenharia de Dados (Reis & Housley) | Português (Google Translate) | 544     | ~1.525           |
| livro_2.pdf   | Deciphering Data Architectures (James Serra)    | Inglês               | 278     | ~699             |

**Total estimado:** ~2.224 chunks. Indexação inicial: 3 a 5 minutos.

---

## 3. Decisões coletadas na entrevista

| Pergunta                                      | Resposta escolhida                        |
|-----------------------------------------------|-------------------------------------------|
| Tópicos prioritários dos livros               | Todos igualmente                          |
| Estilo de resposta                            | Detalhadas com exemplos práticos          |
| Limite de mensagens por sessão                | 20 mensagens com compactação automática   |
| Autenticação na API                           | Sem autenticação (projeto acadêmico)      |

---

## 4. Stack Tecnológica

- **Backend:** FastAPI (Python)
- **Banco vetorial:** ChromaDB
- **Embeddings:** Voyage AI (`voyage-3`)
- **LLM:** Anthropic Claude (`claude-sonnet-4-6`)
- **Gerenciamento de dependências:** Poetry
- **Linting/Formatação:** Ruff
- **Testes:** pytest
- **Documentação:** MkDocs

---

## 5. Funcionalidades Obrigatórias

### 5.1 RAG (Retrieval-Augmented Generation)
- Indexação de PDFs com chunking e embeddings via Voyage AI
- Recuperação dos 3 chunks mais relevantes por consulta (TOP_K_RESULTS=3)
- Normalização de espaços duplos do livro_1 (`re.sub(r'  +', ' ', text)`)
- Tradução automática de trechos do livro_2 para português pelo Claude
- Log de progresso a cada 100 chunks indexados
- Páginas sem texto geram `logger.warning` e continuam sem interromper

### 5.2 Streaming
- Endpoint `POST /chat/stream` retorna Server-Sent Events (SSE)
- Usuário vê a resposta sendo gerada em tempo real

### 5.3 Guard de Escopo (3 estados)
- **IN_SCOPE** → executa RAG + Claude normalmente
- **OUT_OF_SCOPE** → retorna mensagem padrão imediata (< 1ms, sem chamada à API)
- **NEEDS_CONTEXT** → solicita mais detalhes ao usuário (saudações, perguntas vagas)

### 5.4 Histórico de Sessão
- Máximo de 20 mensagens por sessão
- Compactação automática ao atingir o limite
- Armazenamento em memória (sem persistência em banco)

### 5.5 API
- Sem autenticação (projeto acadêmico)
- Endpoints principais:
  - `POST /chat/stream` — conversa com streaming SSE
  - `POST /index` — indexa os PDFs no ChromaDB
  - `GET /health` — status da aplicação

---

## 6. Arquitetura de Arquivos

```
tutorbot/
├── main.py                  # Entrypoint FastAPI
├── core/
│   └── config.py            # Configurações via pydantic-settings
├── models/
│   └── session.py           # Histórico em memória com compactação
├── rag/
│   ├── pdf_loader.py        # Extração, limpeza e chunking dos PDFs
│   └── vector_store.py      # ChromaDB + embeddings Voyage com fallback
├── services/
│   ├── scope_guard.py       # Detecção de perguntas fora do escopo
│   └── tutor_service.py     # Orquestra guard + RAG + Claude + streaming
└── api/
    └── routes.py            # Endpoints FastAPI
```

---

## 7. Convenções de Código

- Type hints em todas as funções
- Docstrings em todas as classes e métodos públicos
- Sem magic numbers — usar `config.py`
- Mocks obrigatórios nos testes (nunca chamar API real)
- Erros Anthropic: capturar `anthropic.APIError`
- ChromaDB vazio: retornar lista vazia, nunca lançar exceção

---

## 8. Critérios de Avaliação do Curso

- [ ] Nome do projeto e objetivo do chatbot
- [ ] Descrição da solução e stack utilizada
- [ ] Link de acesso ao chatbot, repositório ou demonstração
- [ ] Evidências de funcionamento (imagens, vídeo ou documentação)
- [ ] Explicação de como a IA Generativa foi aplicada

---

## 9. Verificação Obrigatória

Após cada alteração de código, executar:

```bash
ruff check . && pytest
```

Ambos devem passar antes de continuar para a próxima etapa.

---

*Aguardando confirmação do usuário para avançar para a Fase 2.*
