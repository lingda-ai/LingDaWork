"""ACL decisions apply to threads and published experts."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from lingdawork.infra import authorization
from lingdawork.infra.gateway.threads import thread_visible_to
from lingdawork.infra.users.groups import expert_visible_to


def _thread() -> Any:
    return SimpleNamespace(thread_id="th1", user_id=1, contributed=False)


def _expert() -> Any:
    return SimpleNamespace(agent_id="a1", user_id=1, is_shared=0)


def test_thread_deny_overrides_owner(monkeypatch: Any) -> None:
    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: False)
    assert thread_visible_to(_thread(), 1) is False


def test_thread_allow_grants_non_owner(monkeypatch: Any) -> None:
    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: True)
    assert thread_visible_to(_thread(), 2) is True


def test_expert_deny_overrides_shared(monkeypatch: Any) -> None:
    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: False)
    row = SimpleNamespace(agent_id="a1", user_id=1, is_shared=1)
    assert expert_visible_to(None, row, user_id=2, is_admin=False) is False


def test_expert_allow_grants_private_expert(monkeypatch: Any) -> None:
    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: True)
    assert expert_visible_to(None, _expert(), user_id=2, is_admin=False) is True


def test_skill_package_store_acl_overrides_private_visibility(monkeypatch: Any) -> None:
    from lingdawork.infra.skills.skill_package_store import SkillPackageStore

    store = object.__new__(SkillPackageStore)
    row = SimpleNamespace(id="p1", created_by="1", shared=False)
    user = SimpleNamespace(id=2, is_admin=False)

    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: True)
    assert store.can_view(row, user) is True

    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: False)
    assert store.can_view(row, user) is False


def test_agent_manager_skill_visibility_honours_acl(monkeypatch: Any) -> None:
    from lingdawork.infra.agents.manager import AgentManager

    mgr = object.__new__(AgentManager)
    mgr._user_is_admin = lambda user_id: False  # type: ignore[method-assign]
    mgr._repos = SimpleNamespace()  # type: ignore[attr-defined]
    package = SimpleNamespace(id="p1", created_by="1", shared=False)

    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: True)
    assert mgr._skill_package_visible(2, package) is True

    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: False)
    assert mgr._skill_package_visible(2, package) is False


def test_skill_router_acl_controls_mount(monkeypatch: Any) -> None:
    from lingdawork.api.routers import skills
    from lingdawork.infra.errors import LingDaWorkError

    user = SimpleNamespace(id=2, is_admin=False)
    row = SimpleNamespace(id="p1", created_by="1", shared=False)
    server = SimpleNamespace(services=SimpleNamespace(repos=object()))

    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: True)
    skills._assert_skill_package_group(server, user, row, "en")

    monkeypatch.setattr(authorization, "resource_decision", lambda *a, **k: False)
    try:
        skills._assert_skill_package_group(server, user, row, "en")
    except LingDaWorkError:
        pass
    else:
        raise AssertionError("explicit deny must block skill package mount")
