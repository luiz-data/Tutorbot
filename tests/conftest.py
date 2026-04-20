"""Shared pytest fixtures."""

import os

# Must be set before any tutorbot modules are imported so pydantic-settings
# can resolve the required google_api_key field.
os.environ.setdefault("GOOGLE_API_KEY", "test-google-api-key-for-ci")

from unittest.mock import MagicMock, patch  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture
def mock_gemini_client(mocker):
    """Patch google.generativeai globally with pre-configured mocks."""
    mock_configure = mocker.patch("google.generativeai.configure")
    mock_model_cls = mocker.patch("google.generativeai.GenerativeModel")
    mock_model = MagicMock()
    mock_model_cls.return_value = mock_model

    # chat().send_message() returns a response with .text
    mock_chat = MagicMock()
    mock_model.start_chat.return_value = mock_chat
    mock_chat.send_message.return_value.text = (
        "Pipeline de dados é... (livro_1.pdf, página 42)"
    )

    # embed_content mock
    mocker.patch(
        "google.generativeai.embed_content",
        return_value={"embedding": [[0.1] * 768]},
    )

    return mock_configure, mock_model_cls


@pytest.fixture
def sample_chunks():
    """Return a small list of sample chunks for indexing tests."""
    return [
        {
            "text": "Texto sobre pipelines de dados.",
            "source": "livro_1.pdf",
            "page": 1,
            "chunk_id": "livro_1.pdf_p1_c0",
        },
        {
            "text": "Data architecture concepts.",
            "source": "livro_2.pdf",
            "page": 15,
            "chunk_id": "livro_2.pdf_p15_c0",
        },
    ]


@pytest.fixture
def api_client() -> TestClient:
    """Return an unpatched TestClient for guard/validation tests."""
    from tutorbot.main import app

    return TestClient(app)


@pytest.fixture
def client() -> TestClient:
    """Return a heavily-patched TestClient for isolated unit-style route tests."""
    mock_store = MagicMock()
    mock_store.count.return_value = 0
    mock_store.search.return_value = []

    with (
        patch("tutorbot.api.routes._store", mock_store),
        patch("tutorbot.api.routes._tutor_service") as mock_service,
    ):
        mock_service._session_store.get.return_value = None
        mock_service._session_store.get_or_create.return_value = MagicMock(
            message_count=0, messages=[]
        )
        from tutorbot.main import app

        yield TestClient(app)
