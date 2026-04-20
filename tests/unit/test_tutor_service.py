"""Unit tests for tutor_service.py."""

from unittest.mock import MagicMock, patch

import pytest

from tutorbot.models.session import SessionStore
from tutorbot.services.tutor_service import TutorService


@pytest.fixture
def mock_service() -> TutorService:
    """Return a TutorService with mocked Gemini model and vector store."""
    mock_store = MagicMock()
    mock_store.search.return_value = [
        {
            "text": "ETL significa Extract Transform Load.",
            "source": "livro_1.pdf",
            "page": 42,
        }
    ]
    mock_sessions = SessionStore()

    with (
        patch("google.generativeai.configure"),
        patch("google.generativeai.GenerativeModel") as mock_model_cls,
    ):
        mock_model = MagicMock()
        mock_model_cls.return_value = mock_model
        mock_chat = MagicMock()
        mock_model.start_chat.return_value = mock_chat
        mock_chat.send_message.return_value.text = (
            "ETL é Extract Transform Load. (livro_1.pdf, página 42)"
        )
        service = TutorService(vector_store=mock_store, session_store=mock_sessions)

    return service


# ---------------------------------------------------------------------------
# chat()
# ---------------------------------------------------------------------------


def test_chat_returns_string(mock_service: TutorService) -> None:
    mock_chat = MagicMock()
    mock_service._model.start_chat.return_value = mock_chat
    mock_chat.send_message.return_value.text = (
        "ETL é Extract Transform Load. (livro_1.pdf, página 42)"
    )
    result = mock_service.chat("s1", "O que é ETL?")
    assert isinstance(result, str)
    assert len(result) > 0


def test_out_of_scope_bypasses_gemini(mock_service: TutorService) -> None:
    """Guard must prevent any Gemini API call for out-of-scope queries."""
    result = mock_service.chat("s1", "Qual a capital do Brasil?")
    assert "Engenharia de Dados" in result
    mock_service._model.start_chat.assert_not_called()


def test_no_context_chat(mock_service: TutorService) -> None:
    """When vector store is empty, Gemini is still called (just without context)."""
    mock_service._vector_store.search.return_value = []
    mock_chat = MagicMock()
    mock_service._model.start_chat.return_value = mock_chat
    mock_chat.send_message.return_value.text = (
        "Não encontrei nos materiais, mas posso ajudar."
    )
    result = mock_service.chat("s1", "O que é um pipeline de dados?")
    assert isinstance(result, str)
    mock_service._model.start_chat.assert_called_once()


def test_api_error_raises_runtime(mock_service: TutorService) -> None:
    mock_chat = MagicMock()
    mock_service._model.start_chat.return_value = mock_chat
    mock_chat.send_message.side_effect = Exception("API quota exceeded")
    with pytest.raises(RuntimeError, match="Erro ao chamar Gemini"):
        mock_service.chat("s1", "O que é pipeline de dados?")


def test_session_history_preserved(mock_service: TutorService) -> None:
    mock_chat = MagicMock()
    mock_service._model.start_chat.return_value = mock_chat
    mock_chat.send_message.return_value.text = "Resposta sobre pipeline."
    mock_service.chat("s2", "O que é pipeline de dados?")
    session = mock_service._session_store.get("s2")
    assert session is not None
    assert session.message_count == 2


def test_session_compaction(mock_service: TutorService) -> None:
    """After 11 exchanges (22 messages), compaction should keep ≤ 20 messages."""
    mock_chat = MagicMock()
    mock_service._model.start_chat.return_value = mock_chat
    mock_chat.send_message.return_value.text = "Resposta."
    for i in range(11):
        mock_service.chat("compact", f"O que é pipeline {i}?")

    session = mock_service._session_store.get("compact")
    assert session is not None
    assert session.message_count <= 20


# ---------------------------------------------------------------------------
# chat_stream()
# ---------------------------------------------------------------------------


def test_stream_yields_chunks(mock_service: TutorService) -> None:
    chunk1 = MagicMock()
    chunk1.text = "Pipeline "
    chunk2 = MagicMock()
    chunk2.text = "de dados "
    chunk3 = MagicMock()
    chunk3.text = "é essencial."

    mock_chat = MagicMock()
    mock_service._model.start_chat.return_value = mock_chat
    mock_chat.send_message.return_value = iter([chunk1, chunk2, chunk3])

    chunks = list(mock_service.chat_stream("s3", "O que é pipeline de dados?"))
    assert "".join(chunks) == "Pipeline de dados é essencial."
