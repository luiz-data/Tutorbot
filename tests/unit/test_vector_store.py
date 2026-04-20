"""Unit tests for vector_store.py."""

import logging
from unittest.mock import MagicMock, patch

import pytest

from tutorbot.rag.vector_store import VectorStore


@pytest.fixture
def mock_store() -> VectorStore:
    """Return a VectorStore with mocked ChromaDB and genai."""
    with (
        patch("tutorbot.rag.vector_store.genai.configure"),
        patch("tutorbot.rag.vector_store.chromadb.PersistentClient"),
    ):
        store = VectorStore()
        store._collection = MagicMock()
        return store


def _setup_embed(store: VectorStore, n: int = 50) -> None:
    """Patch genai.embed_content to return n embeddings."""
    store._embed = MagicMock(return_value=[[0.1] * 768 for _ in range(n)])


# ---------------------------------------------------------------------------
# search
# ---------------------------------------------------------------------------


def test_search_empty_collection(mock_store: VectorStore) -> None:
    mock_store._collection.count.return_value = 0
    assert mock_store.search("O que é ETL?") == []


def test_search_returns_metadata(mock_store: VectorStore) -> None:
    mock_store._collection.count.return_value = 5
    mock_store._embed = MagicMock(return_value=[[0.1] * 768])
    mock_store._collection.query.return_value = {
        "documents": [["Texto sobre ETL.", "Texto sobre pipeline."]],
        "metadatas": [
            [
                {"source": "livro_1.pdf", "page": 10},
                {"source": "livro_2.pdf", "page": 20},
            ]
        ],
    }

    results = mock_store.search("O que é ETL?")
    assert len(results) == 2
    assert results[0]["text"] == "Texto sobre ETL."
    assert results[0]["source"] == "livro_1.pdf"
    assert results[0]["page"] == 10


# ---------------------------------------------------------------------------
# index_chunks
# ---------------------------------------------------------------------------


def test_index_empty_list(mock_store: VectorStore) -> None:
    assert mock_store.index_chunks([]) == 0


def test_index_returns_count(mock_store: VectorStore, sample_chunks) -> None:
    _setup_embed(mock_store)
    total = mock_store.index_chunks(sample_chunks)
    assert total == len(sample_chunks)


def test_index_logs_progress(mock_store: VectorStore, caplog) -> None:
    _setup_embed(mock_store, n=50)
    chunks = [
        {
            "text": f"chunk {i}",
            "source": "livro_1.pdf",
            "page": 1,
            "chunk_id": f"livro_1.pdf_p1_c{i}",
        }
        for i in range(150)
    ]
    with caplog.at_level(logging.INFO, logger="tutorbot.rag.vector_store"):
        total = mock_store.index_chunks(chunks)

    assert total == 150
    progress_logs = [r for r in caplog.records if "Progresso" in r.message]
    assert len(progress_logs) >= 1


# ---------------------------------------------------------------------------
# _embed error handling
# ---------------------------------------------------------------------------


def test_embedding_raises_runtime_on_error(mock_store: VectorStore) -> None:
    """When genai.embed_content raises, RuntimeError is propagated."""
    with patch(
        "tutorbot.rag.vector_store.genai.embed_content",
        side_effect=Exception("quota exceeded"),
    ):
        with pytest.raises(RuntimeError, match="Erro ao gerar embeddings"):
            mock_store._embed(["test text"])
