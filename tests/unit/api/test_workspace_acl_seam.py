"""Workspace file endpoints consult the installed authorizer per path."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from lingdawork.api.common import workspace as workspace_access
from lingdawork.infra import authorization
from lingdawork.infra.errors import LingDaWorkError


class _Authorizer:
    def __init__(self, decision: str | None) -> None:
        self.decision = decision
        self.seen: list[tuple[str, str, str]] = []

    def evaluate(self, context: Any, action: str, resource: Any) -> str | None:
        del context
        self.seen.append((action, resource.resource_type, resource.resource_id))
        return self.decision

    def authorize(self, context: Any, action: str, resource: Any) -> bool:
        return self.decision == "allow"


def _patch(monkeypatch: Any, decision: str | None) -> _Authorizer:
    authorizer = _Authorizer(decision)
    monkeypatch.setattr(
        authorization,
        "extension_registry",
        lambda: SimpleNamespace(authorizer=authorizer),
    )
    return authorizer


def _server() -> Any:
    registry = SimpleNamespace(get_row=lambda agent_id: SimpleNamespace(agent_id=agent_id, user_id=2))
    return SimpleNamespace(app_runtime=SimpleNamespace(agent_registry=registry))


def _user() -> Any:
    return SimpleNamespace(id=1, is_admin=False, username="alice")


def test_workspace_path_deny_blocks_owner(monkeypatch: Any) -> None:
    authorizer = _patch(monkeypatch, "deny")
    with pytest.raises(LingDaWorkError):
        workspace_access.assert_workspace_path_access(
            "a1", "/secret.txt", action="read", user=_user(), server=_server()
        )
    assert authorizer.seen == [("read", "workspace", "a1:/secret.txt")]


def test_workspace_path_allow_and_none_keep_legacy(monkeypatch: Any) -> None:
    _patch(monkeypatch, "allow")
    assert (
        workspace_access.assert_workspace_path_access(
            "a1", "notes.md", action="write", user=_user(), server=_server()
        )
        is True
    )
    _patch(monkeypatch, None)
    assert (
        workspace_access.assert_workspace_path_access(
            "a1", "notes.md", action="write", user=_user(), server=_server()
        )
        is None
    )
