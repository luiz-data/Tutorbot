"""ChromaDB vector store with Google Gemini embeddings."""

import logging
import time

import chromadb
import google.generativeai as genai

from tutorbot.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

COLLECTION_NAME = "tutorbot_chunks"
# Free tier: 100 texts/min. Batch of 10 + 7s sleep = ~85 texts/min.
_EMBED_BATCH_SIZE = 10
_EMBED_SLEEP = 7.0

genai.configure(api_key=settings.google_api_key)


class VectorStore:
    """Manages ChromaDB collection and embeddings via Google Gemini."""

    def __init__(self) -> None:
        """Initialize ChromaDB client."""
        chroma_client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self._collection = chroma_client.get_or_create_collection(COLLECTION_NAME)

    def _embed(self, texts: list[str]) -> list[list[float]]:
        """Gera embeddings via Google gemini-embedding-001 com retry em 429."""
        for attempt in range(4):
            try:
                result = genai.embed_content(
                    model=settings.embedding_model,
                    content=texts,
                    task_type="retrieval_document",
                )
                embeddings = result.get("embedding", [])
                if embeddings and isinstance(embeddings[0], float):
                    return [embeddings]
                return list(embeddings)
            except Exception as e:
                msg = str(e)
                if "429" in msg and attempt < 3:
                    wait = 65 * (attempt + 1)
                    logger.warning("Rate limit — aguardando %ds (tentativa %d/4)", wait, attempt + 1)
                    time.sleep(wait)
                else:
                    raise RuntimeError(
                        f"Erro ao gerar embeddings. Verifique GOOGLE_API_KEY. Detalhe: {e}"
                    ) from e
        raise RuntimeError("Falha ao gerar embeddings após 4 tentativas.")

    def index_chunks(self, chunks: list[dict]) -> int:
        """Indexa chunks com log de progresso a cada 100 chunks.

        Pula chunks já indexados para não desperdiçar quota de embeddings.
        """
        if not chunks:
            return 0

        # Filtra apenas os chunks ainda não indexados
        existing_ids: set[str] = set(self._collection.get(include=[])["ids"])
        chunks = [c for c in chunks if c["chunk_id"] not in existing_ids]

        if not chunks:
            logger.info("Todos os chunks já estão indexados.")
            return self._collection.count()

        total = len(chunks)
        logger.info("Indexando %d chunks novos (%d já existentes)...", total, len(existing_ids))

        indexed = 0

        for i in range(0, total, _EMBED_BATCH_SIZE):
            batch = chunks[i : i + _EMBED_BATCH_SIZE]
            texts = [c["text"] for c in batch]
            ids = [c["chunk_id"] for c in batch]
            metadatas = [{"source": c["source"], "page": c["page"]} for c in batch]
            embeddings = self._embed(texts)

            self._collection.upsert(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
            )
            indexed += len(batch)
            time.sleep(_EMBED_SLEEP)

            if indexed % 100 == 0 or indexed == total:
                logger.info(
                    "Progresso: %d/%d chunks indexados (%.0f%%)",
                    indexed,
                    total,
                    indexed / total * 100,
                )

        logger.info("Indexação concluída: %d chunks no total.", indexed)
        return indexed

    def search(self, query: str, n_results: int | None = None) -> list[dict]:
        """Return the top-k most relevant chunks for the given query.

        Returns an empty list if the collection is empty.
        """
        k = n_results or settings.top_k_results
        try:
            count = self._collection.count()
            if count == 0:
                return []
            embeddings = self._embed([query])
            results = self._collection.query(
                query_embeddings=embeddings,
                n_results=min(k, count),
            )
            docs = results.get("documents", [[]])[0]
            metas = results.get("metadatas", [[]])[0]
            return [
                {
                    "text": doc,
                    "source": meta.get("source", ""),
                    "page": meta.get("page", 0),
                }
                for doc, meta in zip(docs, metas, strict=False)
            ]
        except Exception:
            logger.exception("ChromaDB query failed — returning empty list.")
            return []

    def count(self) -> int:
        """Return the number of chunks currently stored."""
        try:
            return self._collection.count()
        except Exception:
            return 0
