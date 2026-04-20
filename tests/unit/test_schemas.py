"""Unit tests for API schemas."""

import pytest
from pydantic import ValidationError

from tutorbot.api.schemas import (
    ChatRequest,
    ChatResponse,
    DeleteSessionResponse,
    HealthResponse,
    IndexResponse,
)


def test_chat_request_valid() -> None:
    req = ChatRequest(session_id="abc123", message="O que é ETL?")
    assert req.session_id == "abc123"
    assert req.message == "O que é ETL?"


def test_chat_request_empty_message_raises() -> None:
    with pytest.raises(ValidationError):
        ChatRequest(session_id="abc123", message="")


def test_chat_request_empty_session_id_raises() -> None:
    with pytest.raises(ValidationError):
        ChatRequest(session_id="", message="O que é ETL?")


def test_chat_request_message_too_long_raises() -> None:
    with pytest.raises(ValidationError):
        ChatRequest(session_id="s1", message="x" * 2001)


def test_chat_response_valid() -> None:
    resp = ChatResponse(session_id="s1", response="Resposta.", message_count=2)
    assert resp.message_count == 2


def test_health_response_valid() -> None:
    h = HealthResponse(status="ok", indexed_chunks=42, model="claude-sonnet-4-20250514")
    assert h.indexed_chunks == 42


def test_index_response_valid() -> None:
    r = IndexResponse(indexed_chunks=100, message="Indexed 100 chunks successfully.")
    assert r.indexed_chunks == 100


def test_delete_session_response() -> None:
    r = DeleteSessionResponse(session_id="s1", deleted=True)
    assert r.deleted is True
