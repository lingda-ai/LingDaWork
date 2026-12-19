"""Agent routes consult the installed authorizer before legacy ownership checks."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from lingdawork.api.common import agent as agent_access
from lingdawork.infra import authorization
from lingdawork.infra.errors import LingDaWorkError


class _Authorizer:
    def __init__(self, decision: str | None) -> None:
        self.decision = decision

    def evaluate(self, context: Any, action: str, resource: Any) -> str | None:
        del context, action, resource
        return self.decision

    def authorize(self, context: Any, action: str, resource: Any) -> bool:
        return self.decision == "allow"


def _patch(monkeypatch: Any, decision: str | None) -> None:
    monkeypatch.setattr(
        authorization,
        "extension_registry",
        lambda: SimpleNamespace(authorizer=_Authorizer(decision)),
    )


def _row() -> Any:
    return SimpleNamespace(agent_id="a1", id=1, user_id=2, is_shared=0)


def _user() -> Any:
    return SimpleNamespace(id=1, is_admin=False, username="alice")


def test_explicit_deny_blocks_even_a_shared_reader(monkeypatch: Any) -> None:
    _patch(monkeypatch, "deny")
    with pytest.raises(LingDaWorkError):
        agent_access.assert_agent_access_row(_row(), _user())


def test_explicit_allow_grants_write_to_non_owner(monkeypatch: Any) -> None:
    _patch(monkeypatch, "allow")
    agent_access.assert_agent_owner(_row(), _user())


def test_no_rule_still_uses_legacy_owner_check(monkeypatch: Any) -> None:
    _patch(monkeypatch, None)
    with pytest.raises(LingDaWorkError):
        agent_access.assert_agent_owner(_row(), _user())
