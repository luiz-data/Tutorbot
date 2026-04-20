"""Unit tests for scope_guard.py — 20 test cases."""

from tutorbot.services.scope_guard import (
    _CONTINUATION_PATTERN,
    _GREETING_PATTERN,
    NEEDS_CONTEXT_MESSAGES,
    OUT_OF_SCOPE_MESSAGE,
    ScopeResult,
    check_scope,
    get_guard_response,
)

# ---------------------------------------------------------------------------
# IN_SCOPE
# ---------------------------------------------------------------------------


def test_in_scope_pipeline() -> None:
    result, msg = check_scope("o que é pipeline de dados?")
    assert result == ScopeResult.IN_SCOPE
    assert msg is None


def test_in_scope_etl() -> None:
    result, msg = check_scope("diferença entre ETL e ELT")
    assert result == ScopeResult.IN_SCOPE
    assert msg is None


def test_in_scope_sql() -> None:
    result, msg = check_scope("como usar SQL para dados")
    assert result == ScopeResult.IN_SCOPE
    assert msg is None


# ---------------------------------------------------------------------------
# OUT_OF_SCOPE
# ---------------------------------------------------------------------------


def test_out_of_scope_capital() -> None:
    result, msg = check_scope("qual a capital do Brasil")
    assert result == ScopeResult.OUT_OF_SCOPE
    assert msg == OUT_OF_SCOPE_MESSAGE


def test_out_of_scope_futebol() -> None:
    result, msg = check_scope("resultado do futebol de ontem")
    assert result == ScopeResult.OUT_OF_SCOPE


def test_out_of_scope_receita() -> None:
    result, msg = check_scope("receita de bolo de chocolate")
    assert result == ScopeResult.OUT_OF_SCOPE
    assert msg is not None


# ---------------------------------------------------------------------------
# NEEDS_CONTEXT — greetings
# ---------------------------------------------------------------------------


def test_needs_context_greeting_oi() -> None:
    result, msg = check_scope("oi")
    assert result == ScopeResult.NEEDS_CONTEXT
    assert msg == NEEDS_CONTEXT_MESSAGES["greeting"]


def test_needs_context_greeting_bom_dia() -> None:
    result, msg = check_scope("bom dia")
    assert result == ScopeResult.NEEDS_CONTEXT
    assert "TutorBot" in (msg or "")


# ---------------------------------------------------------------------------
# NEEDS_CONTEXT — vague
# ---------------------------------------------------------------------------


def test_needs_context_vague_o_que_e() -> None:
    result, msg = check_scope("o que é?")
    assert result == ScopeResult.NEEDS_CONTEXT
    assert msg == NEEDS_CONTEXT_MESSAGES["generic"]


def test_needs_context_vague_pode_explicar() -> None:
    result, msg = check_scope("pode explicar?")
    assert result == ScopeResult.NEEDS_CONTEXT
    assert msg == NEEDS_CONTEXT_MESSAGES["generic"]


# ---------------------------------------------------------------------------
# NEEDS_CONTEXT — continuations
# ---------------------------------------------------------------------------


def test_needs_context_continuation_sim() -> None:
    result, msg = check_scope("sim")
    assert result == ScopeResult.NEEDS_CONTEXT
    assert msg == NEEDS_CONTEXT_MESSAGES["continuation"]


def test_needs_context_continuation_entendi() -> None:
    result, msg = check_scope("entendi")
    assert result == ScopeResult.NEEDS_CONTEXT
    assert msg == NEEDS_CONTEXT_MESSAGES["continuation"]


# ---------------------------------------------------------------------------
# Ambiguous → IN_SCOPE (Claude decides)
# ---------------------------------------------------------------------------


def test_ambiguous_is_in_scope() -> None:
    result, msg = check_scope("Como melhorar performance do sistema?")
    assert result == ScopeResult.IN_SCOPE
    assert msg is None


# ---------------------------------------------------------------------------
# Pattern constant type checks (not tuple indices)
# ---------------------------------------------------------------------------


def test_greeting_pattern_constant_used() -> None:
    assert isinstance(_GREETING_PATTERN, str)


def test_continuation_pattern_constant_used() -> None:
    assert isinstance(_CONTINUATION_PATTERN, str)


# ---------------------------------------------------------------------------
# get_guard_response and is_in_scope helpers
# ---------------------------------------------------------------------------


def test_get_guard_response_returns_none_for_in_scope() -> None:
    assert get_guard_response("O que é Data Lake?") is None


def test_get_guard_response_returns_string_for_out_of_scope() -> None:
    msg = get_guard_response("Qual a capital da França?")
    assert isinstance(msg, str)
    assert len(msg) > 0


def test_get_guard_response_returns_string_for_needs_context() -> None:
    msg = get_guard_response("olá")
    assert isinstance(msg, str)
    assert len(msg) > 0


def test_greeting_message_invites_conversation() -> None:
    msg = NEEDS_CONTEXT_MESSAGES["greeting"]
    assert "TutorBot" in msg
    assert "Engenharia de Dados" in msg


def test_out_of_scope_message_lists_topics() -> None:
    assert "ETL" in OUT_OF_SCOPE_MESSAGE
    assert "pipeline" in OUT_OF_SCOPE_MESSAGE.lower()
