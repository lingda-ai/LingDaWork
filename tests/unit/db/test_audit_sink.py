"""The audit repository exposes a best-effort append-only sink."""

from __future__ import annotations

from pathlib import Path

from lingdawork.infra.db.migrate import run_migrations
from lingdawork.infra.db.pool import SqlitePool
from lingdawork.infra.db.repos.audit import AuditRepo
from lingdawork.infra.tenancy import TenantContext, use_tenant


def _db(tmp_path: Path) -> SqlitePool:
    pool = SqlitePool(tmp_path / "audit-sink.db")
    run_migrations(pool)
    return pool


def test_sink_receives_committed_event(tmp_path: Path) -> None:
    db = _db(tmp_path)
    events: list[dict[str, object]] = []
    repo = AuditRepo(db)
    repo.set_sink(events.append)
    with use_tenant(TenantContext(tenant_id="acme", tenant_slug="acme")):
        repo.write(actor="alice", action="auth.login", target="alice")
    assert len(events) == 1
    assert events[0]["action"] == "auth.login"
    assert events[0]["tenant_id"] == "acme"
    assert repo.query(tenant_id="acme")[0].actor == "alice"


def test_broken_sink_does_not_break_primary_audit_write(tmp_path: Path) -> None:
    db = _db(tmp_path)
    repo = AuditRepo(db)

    def broken(event: dict[str, object]) -> None:
        raise RuntimeError("sink down")

    repo.set_sink(broken)
    repo.user_event("bob", "agent.delete", target="a1")
    rows = repo.query(tenant_id="default")
    assert len(rows) == 1
    assert rows[0].action == "agent.delete"
