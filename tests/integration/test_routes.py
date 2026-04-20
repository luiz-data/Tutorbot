"""Integration tests for FastAPI routes."""

from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from tutorbot.main import app
from tutorbot.models.session import Session

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _patched_client(mock_service=None, mock_store=None) -> TestClient:
    """Context manager helper — caller must use `with`."""
    patches = []
    if mock_store is not None:
        patches.append(patch("tutorbot.api.routes._store", mock_store))
    if mock_service is not None:
        patches.append(patch("tutorbot.api.routes._tutor_service", mock_service))
    from contextlib import ExitStack

    stack = ExitStack()
    for p in patches:
        stack.enter_context(p)
    return stack, TestClient(app)


# ---------------------------------------------------------------------------
# /health
# ---------------------------------------------------------------------------


def test_health_returns_ok() -> None:
    mock_store = MagicMock()
    mock_store.count.return_value = 0

    with patch("tutorbot.api.routes._store", mock_store):
        with TestClient(app) as client:
            response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "indexed_chunks" in data
    assert "model" in data


# ---------------------------------------------------------------------------
# /chat
# ---------------------------------------------------------------------------


def test_chat_success() -> None:
    session = Session(session_id="t1")
    mock_service = MagicMock()
    mock_service.chat.return_value = (
        "ETL é Extract Transform Load. (livro_1.pdf, página 87)"
    )
    mock_service._session_store.get_or_create.return_value = session

    with patch("tutorbot.api.routes._tutor_service", mock_service):
        with TestClient(app) as client:
            response = client.post(
                "/chat",
                json={"session_id": "t1", "message": "O que é ETL?"},
            )

    assert response.status_code == 200
    data = response.json()
    assert "livro_1.pdf" in data["response"]
    assert "session_id" in data
    assert "message_count" in data


def test_chat_out_of_scope_fast() -> None:
    """Guard returns immediately — no Claude API call, < 100 ms."""
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={"session_id": "t0", "message": "Qual a capital do Brasil?"},
        )
    assert response.status_code == 200
    assert "Engenharia de Dados" in response.json()["response"]


def test_chat_greeting_asks_for_context() -> None:
    """'olá' triggers NEEDS_CONTEXT — no Claude call."""
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={"session_id": "greet", "message": "olá"},
        )
    assert response.status_code == 200
    assert "TutorBot" in response.json()["response"]


def test_chat_vague_asks_for_context() -> None:
    """Vague question triggers NEEDS_CONTEXT — no Claude call."""
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={"session_id": "vague", "message": "pode explicar?"},
        )
    assert response.status_code == 200
    response_text = response.json()["response"]
    assert len(response_text) > 0


def test_chat_empty_message() -> None:
    with TestClient(app) as client:
        response = client.post("/chat", json={"session_id": "s1", "message": ""})
    assert response.status_code == 422


def test_chat_message_too_long() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/chat", json={"session_id": "s1", "message": "x" * 2001}
        )
    assert response.status_code == 422


# ---------------------------------------------------------------------------
# /chat/stream
# ---------------------------------------------------------------------------


def test_chat_stream_success() -> None:
    with patch(
        "tutorbot.api.routes._tutor_service.chat_stream",
        return_value=iter(["Pipeline de dados é..."]),
    ):
        with TestClient(app) as client:
            response = client.post(
                "/chat/stream",
                json={"session_id": "t1", "message": "O que é pipeline de dados?"},
            )

    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    assert "data: Pipeline de dados é..." in response.text
    assert "data: [DONE]" in response.text


# ---------------------------------------------------------------------------
# /sessions
# ---------------------------------------------------------------------------


def test_session_not_found() -> None:
    mock_service = MagicMock()
    mock_service._session_store.get.return_value = None

    with patch("tutorbot.api.routes._tutor_service", mock_service):
        with TestClient(app) as client:
            response = client.get("/sessions/nonexistent-id")

    assert response.status_code == 404


# ---------------------------------------------------------------------------
# /index
# ---------------------------------------------------------------------------


def test_index_directory_not_found() -> None:
    with patch(
        "tutorbot.api.routes.PDFLoader.load_directory",
        side_effect=FileNotFoundError("PDF directory not found: /bad/path"),
    ):
        with TestClient(app) as client:
            response = client.post(
                "/index", json={"directory": "/bad/path/that/does/not/exist"}
            )

    assert response.status_code == 404
