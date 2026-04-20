"""Detecção rápida de perguntas fora do escopo de Engenharia de Dados.

Executa localmente sem chamada de API — resposta imediata ao usuário.
Três estados: IN_SCOPE, OUT_OF_SCOPE, NEEDS_CONTEXT.

A abordagem NEEDS_CONTEXT é intencional: em vez de bloquear mensagens
curtas ou ambíguas por tamanho, o guard pede mais contexto de forma
natural — como um tutor humano faria. Isso mantém a conversa fluida
e não frustra o usuário.
"""

import re
from enum import Enum


class ScopeResult(Enum):
    """Resultado da verificação de escopo."""

    IN_SCOPE = "in_scope"
    OUT_OF_SCOPE = "out_of_scope"
    NEEDS_CONTEXT = "needs_context"


_IN_SCOPE_TERMS: frozenset[str] = frozenset(
    {
        # Core DE
        "pipeline",
        "dado",
        "data",
        "engenharia",
        "engineering",
        "etl",
        "elt",
        "ingestão",
        "ingest",
        "transformação",
        "transform",
        "warehouse",
        "lakehouse",
        "lake",
        "datalake",
        "mesh",
        "batch",
        "stream",
        "streaming",
        "kafka",
        "spark",
        "airflow",
        "dbt",
        "orchestr",
        "orquestr",
        # Armazenamento
        "banco",
        "database",
        "tabela",
        "table",
        "schema",
        "partição",
        "partition",
        "index",
        "índice",
        "storage",
        "armazenamento",
        "parquet",
        "avro",
        "orc",
        "delta",
        "iceberg",
        "hudi",
        # Cloud e plataformas
        "bigquery",
        "redshift",
        "snowflake",
        "databricks",
        "synapse",
        "s3",
        "gcs",
        "blob",
        "hdfs",
        "hive",
        "presto",
        "trino",
        # Qualidade e governança
        "qualidade",
        "quality",
        "linhagem",
        "lineage",
        "catálogo",
        "catalog",
        "governança",
        "governance",
        "metadata",
        "metadado",
        # Modelagem
        "dimensional",
        "star schema",
        "fato",
        "dimensão",
        "fact",
        "dimension",
        "modelo",
        "model",
        "normalização",
        "normalization",
        # Python e SQL para dados
        "pandas",
        "polars",
        "pyspark",
        "sql",
        "query",
        "consulta",
        # Conceitos dos livros
        "arquitetura",
        "architecture",
        "fundamento",
        "foundation",
        "ciclo de vida",
        "lifecycle",
        "fonte",
        "source",
        "destino",
        "sink",
        "api",
        "rest",
        "json",
        "csv",
    }
)

_OUT_OF_SCOPE_TERMS: frozenset[str] = frozenset(
    {
        "receita",
        "culinária",
        "futebol",
        "copa",
        "esporte",
        "time de futebol",
        "gol",
        "campeonato",
        "música",
        "filme",
        "série",
        "novela",
        "celebridade",
        "moda",
        "viagem",
        "turismo",
        "horóscopo",
        "astrologia",
        "política",
        "religião",
        "capital",
        "presidente",
        "país",
        "cidade",
        "geografia",
        "história",
        "guerra",
        "biologia",
        "química",
        "física",
        "matemática pura",
        "álgebra",
        "cálculo",
        "amor",
        "relacionamento",
        "namoro",
    }
)

_GREETING_PATTERN: str = r"^(oi|olá|ola|bom dia|boa tarde|boa noite|hey|hi|hello)\?*$"

_CONTINUATION_PATTERN: str = (
    r"^(sim|não|nao|ok|certo|entendi|tudo bem|claro|perfeito)\?*$"
)

_VAGUE_PATTERNS: tuple[str, ...] = (
    r"^o que (é|sao|são)\?*$",
    r"^pode (explicar|detalhar|falar)\?*$",
    r"^como (funciona|fazer|se faz)\?*$",
    r"^me (explica|conta|fala)\?*$",
    r"^\?+$",
)

OUT_OF_SCOPE_MESSAGE = (
    "Essa pergunta está fora do meu escopo. "
    "Sou especializado em Engenharia de Dados e posso te ajudar com: "
    "pipelines, ETL/ELT, data warehouses, data lakes, streaming, "
    "modelagem dimensional, qualidade de dados, orquestração e arquiteturas "
    "de dados modernas. O que gostaria de saber sobre esses temas?"
)

NEEDS_CONTEXT_MESSAGES: dict[str, str] = {
    "greeting": (
        "Olá! Sou o TutorBot, seu assistente de Engenharia de Dados. "
        "Posso te ajudar com pipelines, ETL/ELT, data warehouses, "
        "data lakes, streaming e muito mais. "
        "Qual é a sua dúvida hoje?"
    ),
    "generic": (
        "Claro! Sobre qual conceito de Engenharia de Dados você gostaria "
        "de saber mais? Por exemplo: pipelines, ETL, data warehouse, "
        "data lake, streaming, modelagem dimensional..."
    ),
    "continuation": (
        "Pode continuar! Qual é a sua próxima dúvida sobre " "Engenharia de Dados?"
    ),
}


def check_scope(message: str) -> tuple[ScopeResult, str | None]:
    """Verifica o escopo da mensagem e retorna resultado + resposta sugerida.

    Cinco camadas de verificação (sem bloqueio por tamanho):
    1. Saudações → NEEDS_CONTEXT com convite à conversa
    2. Confirmações curtas → NEEDS_CONTEXT convidando a continuar
    3. Padrões vagos sem substantivo → NEEDS_CONTEXT pedindo o tema
    4. Termos fora do escopo → OUT_OF_SCOPE com mensagem padrão
    5. Termos dentro do escopo → IN_SCOPE
    6. Ambíguo → IN_SCOPE (deixa o Claude decidir)

    Args:
        message: Mensagem do usuário.

    Returns:
        Tupla (ScopeResult, mensagem_sugerida).
        mensagem_sugerida é None quando IN_SCOPE.
    """
    normalized = message.lower().strip()
    normalized_clean = re.sub(r"[^\w\s]", " ", normalized).strip()

    # Camada 1: saudações
    if re.match(_GREETING_PATTERN, normalized_clean):
        return ScopeResult.NEEDS_CONTEXT, NEEDS_CONTEXT_MESSAGES["greeting"]

    # Camada 2: confirmações curtas
    if re.match(_CONTINUATION_PATTERN, normalized_clean):
        return ScopeResult.NEEDS_CONTEXT, NEEDS_CONTEXT_MESSAGES["continuation"]

    # Camada 3: padrões vagos sem substantivo
    for pattern in _VAGUE_PATTERNS:
        if re.match(pattern, normalized_clean):
            return ScopeResult.NEEDS_CONTEXT, NEEDS_CONTEXT_MESSAGES["generic"]

    # Camada 4: termos claramente fora do escopo
    for term in _OUT_OF_SCOPE_TERMS:
        if term in normalized_clean:
            return ScopeResult.OUT_OF_SCOPE, OUT_OF_SCOPE_MESSAGE

    # Camada 5: termos dentro do escopo
    for term in _IN_SCOPE_TERMS:
        if term in normalized_clean:
            return ScopeResult.IN_SCOPE, None

    # Caso ambíguo: deixa o Claude decidir
    return ScopeResult.IN_SCOPE, None


def is_in_scope(message: str) -> bool:
    """Retorna True se a mensagem deve prosseguir para o Claude."""
    result, _ = check_scope(message)
    return result == ScopeResult.IN_SCOPE


def get_guard_response(message: str) -> str | None:
    """Retorna resposta do guard se aplicável, None se deve seguir para Claude.

    Use esta função no TutorService para verificar antes de chamar o Claude.

    Returns:
        String com resposta imediata (fora de escopo ou pedido de contexto),
        ou None se deve prosseguir normalmente para RAG + Claude.
    """
    result, response = check_scope(message)
    if result == ScopeResult.IN_SCOPE:
        return None
    return response
