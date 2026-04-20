"""Pydantic schemas for API request and response models."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request body for chat endpoints."""

    session_id: str = Field(..., min_length=1, max_length=64)
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    """Response body for the non-streaming chat endpoint."""

    session_id: str
    response: str
    message_count: int


class HealthResponse(BaseModel):
    """Response body for the health check endpoint."""

    status: str
    indexed_chunks: int
    model: str


class IndexRequest(BaseModel):
    """Optional request body for the index endpoint."""

    directory: str | None = None


class IndexResponse(BaseModel):
    """Response body for the indexing endpoint."""

    indexed_chunks: int
    message: str


class SessionResponse(BaseModel):
    """Response body with session details."""

    session_id: str
    message_count: int
    messages: list[dict]


class DeleteSessionResponse(BaseModel):
    """Response body after deleting a session."""

    session_id: str
    deleted: bool


class ErrorResponse(BaseModel):
    """Standard error response body."""

    detail: str
