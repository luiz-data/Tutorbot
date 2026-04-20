"""In-memory session history with automatic compaction."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal

from tutorbot.core.config import get_settings


@dataclass
class Message:
    """Single chat message."""

    role: Literal["user", "assistant"]
    content: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass
class Session:
    """Chat session holding message history with auto-compaction."""

    session_id: str
    messages: list[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def add_message(self, role: Literal["user", "assistant"], content: str) -> None:
        """Append a message and compact when the limit is exceeded."""
        self.messages.append(Message(role=role, content=content))
        settings = get_settings()
        if len(self.messages) > settings.session_max_messages:
            self._compact()

    def _compact(self) -> None:
        """Preserve first 2 messages and the (max - 2) most recent ones."""
        settings = get_settings()
        keep = settings.session_max_messages - 2
        self.messages = self.messages[:2] + self.messages[-keep:]

    def clear(self) -> None:
        """Remove all messages from the session."""
        self.messages = []

    @property
    def message_count(self) -> int:
        """Return the current number of messages."""
        return len(self.messages)


class SessionStore:
    """In-memory store for chat sessions."""

    def __init__(self) -> None:
        """Initialize empty store."""
        self._sessions: dict[str, Session] = {}

    def get_or_create(self, session_id: str) -> Session:
        """Return existing session or create a new one."""
        if session_id not in self._sessions:
            self._sessions[session_id] = Session(session_id=session_id)
        return self._sessions[session_id]

    def get(self, session_id: str) -> Session | None:
        """Return session if it exists, otherwise None."""
        return self._sessions.get(session_id)

    def delete(self, session_id: str) -> None:
        """Remove a session from the store."""
        self._sessions.pop(session_id, None)

    def list_sessions(self) -> list[str]:
        """Return all active session IDs."""
        return list(self._sessions.keys())
