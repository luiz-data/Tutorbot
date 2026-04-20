"""FastAPI route definitions."""

import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from tutorbot.api.schemas import (
    ChatRequest,
    ChatResponse,
    DeleteSessionResponse,
    HealthResponse,
    IndexRequest,
    IndexResponse,
    SessionResponse,
)
from tutorbot.core.config import get_settings
from tutorbot.rag.pdf_loader import PDFLoader
from tutorbot.rag.vector_store import VectorStore
from tutorbot.services.tutor_service import TutorService

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter()

_store = VectorStore()
_tutor_service = TutorService(vector_store=_store)


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health() -> HealthResponse:
    """Return application health status and chunk count."""
    return HealthResponse(
        status="ok",
        indexed_chunks=_store.count(),
        model=settings.gemini_model,
    )


@router.post("/index", response_model=IndexResponse, tags=["System"])
def index_pdfs(body: IndexRequest | None = None) -> IndexResponse:
    """Load all PDFs from the data directory and index them into ChromaDB."""
    pdf_dir = (
        Path(body.directory) if body and body.directory else Path(settings.pdf_data_dir)
    )

    loader = PDFLoader()
    try:
        chunks = loader.load_directory(pdf_dir)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    if not chunks:
        raise HTTPException(
            status_code=404, detail="No PDF files found in data directory."
        )

    total = _store.index_chunks(chunks)
    return IndexResponse(
        indexed_chunks=total, message=f"Indexed {total} chunks successfully."
    )


@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
def chat(request: ChatRequest) -> ChatResponse:
    """Return a complete response for the given message."""
    response_text = _tutor_service.chat(
        session_id=request.session_id,
        user_message=request.message,
    )
    session = _tutor_service._session_store.get_or_create(request.session_id)
    return ChatResponse(
        session_id=request.session_id,
        response=response_text,
        message_count=session.message_count,
    )


@router.post("/chat/stream", tags=["Chat"])
def chat_stream(request: ChatRequest) -> StreamingResponse:
    """Envia mensagem e recebe resposta em streaming (SSE).

    Recomendado para interfaces que exibem a resposta em tempo real.
    O guard de escopo executa antes do stream — resposta imediata
    se a pergunta estiver fora do tema.
    """

    def generate():
        try:
            for chunk in _tutor_service.chat_stream(
                session_id=request.session_id,
                user_message=request.message,
            ):
                yield f"data: {chunk}\n\n"
        except RuntimeError as exc:
            yield f"data: [ERRO] {exc}\n\n"
        finally:
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/sessions/{session_id}", response_model=SessionResponse, tags=["Sessions"])
def get_session(session_id: str) -> SessionResponse:
    """Return details for an existing session."""
    session = _tutor_service._session_store.get(session_id)
    if session is None:
        raise HTTPException(
            status_code=404, detail=f"Session '{session_id}' not found."
        )
    return SessionResponse(
        session_id=session.session_id,
        message_count=session.message_count,
        messages=[{"role": m.role, "content": m.content} for m in session.messages],
    )


@router.delete(
    "/sessions/{session_id}", response_model=DeleteSessionResponse, tags=["Sessions"]
)
def delete_session(session_id: str) -> DeleteSessionResponse:
    """Delete an existing session."""
    session = _tutor_service._session_store.get(session_id)
    if session is None:
        raise HTTPException(
            status_code=404, detail=f"Session '{session_id}' not found."
        )
    _tutor_service._session_store.delete(session_id)
    return DeleteSessionResponse(session_id=session_id, deleted=True)
