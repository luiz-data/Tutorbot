# TutorBot — Exemplos de Conversa

Verificações:
- ✅ Toda resposta de ED cita livro e página
- ✅ Trechos do livro_2 estão em português
- ✅ Pergunta fora do escopo retornou mensagem padrão sem mencionar Claude

---

## 1. Saudação → NEEDS_CONTEXT (sem custo de API)

**Usuário:** `olá`

**TutorBot:**
> Olá! Sou o TutorBot, seu assistente de Engenharia de Dados.
> Posso te ajudar com pipelines, ETL/ELT, data warehouses,
> data lakes, streaming e muito mais. Qual é a sua dúvida hoje?

*Guard: NEEDS_CONTEXT → resposta imediata, 0 tokens consumidos.*

---

## 2. Pergunta vaga → NEEDS_CONTEXT (sem custo de API)

**Usuário:** `pode explicar?`

**TutorBot:**
> Claro! Sobre qual conceito de Engenharia de Dados você gostaria
> de saber mais? Por exemplo: pipelines, ETL, data warehouse,
> data lake, streaming, modelagem dimensional...

*Guard: NEEDS_CONTEXT → resposta imediata, 0 tokens consumidos.*

---

## 3. Fora do escopo → OUT_OF_SCOPE (sem custo de API)

**Usuário:** `qual a capital do Brasil?`

**TutorBot:**
> Essa pergunta está fora do meu escopo. Sou especializado em Engenharia
> de Dados e posso te ajudar com: pipelines, ETL/ELT, data warehouses,
> data lakes, streaming, modelagem dimensional, qualidade de dados,
> orquestração e arquiteturas de dados modernas.
> O que gostaria de saber sobre esses temas?

*Guard: OUT_OF_SCOPE → resposta em < 1ms, 0 tokens consumidos.*

---

## 4. Pergunta IN_SCOPE — citação livro_1.pdf (PT)

**Usuário:** `O que é um pipeline de dados?`

**TutorBot (streaming):**
> Um pipeline de dados é um conjunto de processos automatizados que
> movem, transformam e carregam dados de uma ou mais fontes para um
> destino final, como um data warehouse ou data lake.
>
> Conforme descrito no livro de referência, pipelines modernos seguem
> o ciclo de vida de engenharia de dados: geração → armazenamento →
> ingestão → transformação → servir dados. **(livro_1.pdf, página 87)**
>
> **Exemplo prático:** Um pipeline de ingestão diária que extrai dados
> de uma API REST, normaliza os tipos de dados com dbt e carrega no
> BigQuery para consumo pelos times de Analytics.

*Guard: IN_SCOPE → RAG (3 chunks) + Claude claude-sonnet-4-20250514 → SSE.*

---

## 5. Pergunta IN_SCOPE — citação livro_2.pdf (EN → PT)

**Usuário:** `O que é data lakehouse?`

**TutorBot (streaming):**
> O Data Lakehouse é uma arquitetura moderna que combina as vantagens
> do Data Lake (armazenamento barato e flexível) com as do Data Warehouse
> (transações ACID, governança e performance de queries).
>
> Traduzido do livro de referência em inglês:
> *"O lakehouse elimina a necessidade de mover dados entre sistemas,
> permitindo análises diretas sobre o armazenamento de objetos com
> suporte a SQL e machine learning."*
> **(livro_2.pdf, página 43)**
>
> Tecnologias que implementam a arquitetura lakehouse incluem
> Delta Lake (Databricks), Apache Iceberg e Apache Hudi.

*Guard: IN_SCOPE → RAG (3 chunks de livro_2) + Claude → tradução automática → SSE.*

---

## 6. Multi-turn — contexto preservado

**Usuário:** `O que é ETL?`

**TutorBot:**
> ETL (Extract, Transform, Load) é o processo de extrair dados de
> fontes diversas, transformá-los para o formato desejado e carregá-los
> no destino final. **(livro_1.pdf, página 52)**

---

**Usuário:** `Qual a diferença para ELT?`

**TutorBot:**
> Ótima pergunta de acompanhamento! No ELT (Extract, Load, Transform),
> os dados são carregados **primeiro** no destino (data lake ou warehouse)
> e a transformação acontece depois, aproveitando o poder de processamento
> do próprio destino como BigQuery ou Snowflake.
>
> Enquanto o ETL é mais adequado para sistemas legados com data warehouses
> relacionais, o ELT se tornou padrão em arquiteturas modernas de nuvem.
> **(livro_1.pdf, página 58)**

*Session `aluno-001` — 4 mensagens, contexto preservado pelo session_id.*

---

## 7. Sessão com 20+ mensagens — compactação automática

Após 11 trocas (22 mensagens):

```bash
curl http://localhost:8000/sessions/aluno-001
# {"session_id": "aluno-001", "message_count": 20, ...}
```

*Compactação preserva 2 primeiras + 18 mais recentes = 20 mensagens.*
