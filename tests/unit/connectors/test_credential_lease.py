"""Credential refresh uses the same row lease as channels and cron."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from lingdawork.config import LingDaWorkConfig
from lingdawork.infra.connectors.service import ConnectorService
from lingdawork.infra.db.lease import LEASE_SECONDS
from lingdawork.infra.db.migrate import run_migrations
from lingdawork.infra.db.pool import SqlitePool
from lingdawork.infra.db.repos.connectors import ConnectorRepo
from lingdawork.infra.db.repos.secrets import SecretRepo
from lingdawork.infra.db.repos.settings import SettingsRepo
from lingdawork.infra.db.repos.users import UserRepo


def _service(pool: SqlitePool) -> tuple[ConnectorRepo, ConnectorService]:
    repo = ConnectorRepo(pool)
    service = ConnectorService(
        repo=repo,
        secret_repo=SecretRepo(pool),
        settings_repo=SettingsRepo(pool),
        config=LingDaWorkConfig(),
    )
    return repo, service


@pytest.mark.asyncio
async def test_held_lease_skips_oauth_refresh_and_release_allows_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pool = SqlitePool(tmp_path / "lingdawork.db")
    run_migrations(pool)
    user_id = UserRepo(pool).create(username="alice", password_hash="h", role="user")
    repo, service = _service(pool)
    instance_id = "notion-lease"
    repo.create(
        instance_id=instance_id,
        user_id=user_id,
        kind="notion",
        display_name="Notion",
        mcp_server_name="notion__lease",
    )
    service.encrypt_and_store(
        instance_id=instance_id,
        payload={
            "access_token": "old-access",
            "refresh_token": "old-refresh",
            "expires_at": int(time.time()) - 30,
        },
    )
    calls: list[str] = []

    async def _refresh(**_kwargs: object) -> dict[str, object]:
        calls.append("provider")
        return {
            "access_token": "new-access",
            "refresh_token": "new-refresh",
            "expires_at": int(time.time()) + 3600,
        }

    monkeypatch.setattr(
        "lingdawork.infra.connectors.service.refresh_oauth_credentials",
        _refresh,
    )
    held = repo.claim_credential_lease(instance_id, owner="other-node", lease_seconds=LEASE_SECONDS)
    assert held is not None

    stale = await service.ensure_fresh_credentials(instance_id, "notion")
    assert calls == []
    assert stale["access_token"] == "old-access"

    assert repo.release_credential_lease(instance_id, token=str(held.cred_lease_token)) is True
    fresh = await service.ensure_fresh_credentials(instance_id, "notion")
    assert calls == ["provider"]
    assert fresh["access_token"] == "new-access"
    row = repo.get(instance_id)
    assert row is not None
    assert row.cred_lease_token is None
    pool.close()
