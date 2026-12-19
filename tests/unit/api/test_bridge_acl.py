"""Bridge read/manage helpers honour explicit resource ACL decisions."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from lingdawork.api.routers import bridge as router
from lingdawork.infra.errors import LingDaWorkError


class _Mgr:
    def __init__(self, row: Any) -> None:
        self.row = row

    def get(self, connection_id: str) -> Any:
        return self.row

    def get_owned(self, connection_id: str, owner_user_id: int) -> Any:
        assert int(owner_user_id) == int(self.row.owner_user_id)
        return self.row


def _server(row: Any) -> Any:
    return SimpleNamespace(
        app_runtime=SimpleNamespace(bridge_manager=_Mgr(row)),
        services=SimpleNamespace(repos=None),
    )


def _row(owner: int = 1, shared: bool = False) -> Any:
    return SimpleNamespace(connection_id="c1", owner_user_id=owner, shared=shared)


def _user(user_id: int, admin: bool = False) -> Any:
    return SimpleNamespace(id=user_id, is_admin=admin)


def test_owner_still_reads_without_acl(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(router, "resource_decision", lambda *a, **k: None)
    row = _row()
    assert router._require_readable(_server(row), "c1", _user(1)) is row


def test_explicit_deny_blocks_owner(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(router, "resource_decision", lambda *a, **k: False)
    with pytest.raises(LingDaWorkError):
        router._require_readable(_server(_row()), "c1", _user(1))


def test_explicit_allow_grants_private_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(router, "resource_decision", lambda *a, **k: True)
    row = _row()
    assert router._require_readable(_server(row), "c1", _user(2)) is row


def test_manage_requires_grant_for_non_owner(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(router, "resource_decision", lambda *a, **k: None)
    with pytest.raises(LingDaWorkError):
        router._require_manage(_server(_row()), "c1", _user(2))


def test_manage_grant_allows_non_owner(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(router, "resource_decision", lambda *a, **k: True)
    row = _row()
    assert router._require_manage(_server(row), "c1", _user(2)) is row


def test_manage_deny_blocks_owner(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(router, "resource_decision", lambda *a, **k: False)
    with pytest.raises(LingDaWorkError):
        router._require_manage(_server(_row()), "c1", _user(1))
