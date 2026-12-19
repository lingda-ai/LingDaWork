"""Cross-replica proactive-care lease."""

from __future__ import annotations

from pathlib import Path

from lingdawork.infra.db.migrate import run_migrations
from lingdawork.infra.db.pool import SqlitePool
from lingdawork.infra.db.repos.care_lease import CareLeaseRepo
from lingdawork.infra.tenancy import TenantContext, use_tenant


def test_only_one_replica_claims_an_agent(tmp_path: Path) -> None:
    db = SqlitePool(tmp_path / "care.db")
    run_migrations(db)
    repo = CareLeaseRepo(db)
    first = repo.claim("agent-1", owner="replica-a")
    assert first is not None
    assert repo.claim("agent-1", owner="replica-b") is None
    repo.release("agent-1", token=first)
    second = repo.claim("agent-1", owner="replica-b")
    assert second is not None


def test_lease_is_tenant_scoped(tmp_path: Path) -> None:
    db = SqlitePool(tmp_path / "care-tenant.db")
    run_migrations(db)
    repo = CareLeaseRepo(db)
    with use_tenant(TenantContext(tenant_id="acme", tenant_slug="acme")):
        assert repo.claim("agent-1", owner="a") is not None
    with use_tenant(TenantContext(tenant_id="beta", tenant_slug="beta")):
        assert repo.claim("agent-1", owner="b") is not None
