"""tests/unit/test_shared.py"""

from __future__ import annotations

from pathlib import Path

from lingdawork.config import LingDaWorkConfig
from lingdawork.infra.db.migrate import run_migrations
from lingdawork.infra.db.pool import SqlitePool
from lingdawork.infra.db.repos.sso import SsoRepo
from lingdawork.infra.db.services import SharedServices, build_shared_services
from lingdawork.infra.utils.paths import PathLayout


def test_build_shared_services(tmp_path: Path):
    cfg = LingDaWorkConfig()
    paths = PathLayout(tmp_path / ".lingdawork")
    paths.ensure_root()
    db = SqlitePool(paths.db)
    run_migrations(db)
    services = build_shared_services(db=db, paths=paths, config=cfg)
    assert isinstance(services, SharedServices)
    assert services.db is db
    assert services.paths is paths
    assert services.config is cfg
    # all repos resolved
    assert services.user_repo.count() == 0
    assert isinstance(services.sso_repo, SsoRepo)
