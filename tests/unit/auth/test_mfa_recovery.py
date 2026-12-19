"""Recovery code atomic single-spend."""

from __future__ import annotations

from pathlib import Path

import pytest

from lingdawork.infra.auth.mfa import recovery as recovery_mod
from lingdawork.infra.db.migrate import run_migrations
from lingdawork.infra.db.pool import SqlitePool
from lingdawork.infra.db.repos.user_recovery_codes import UserRecoveryCodeRepo
from lingdawork.infra.db.repos.users import UserRepo
from lingdawork.infra.users.password import hash_password


@pytest.fixture()
def repo(tmp_path: Path):
    pool = SqlitePool(tmp_path / "lingdawork.db")
    run_migrations(pool)
    users = UserRepo(pool)
    uid = users.create(
        username="alice",
        password_hash=hash_password("Password1"),
        role="user",
    )
    return uid, UserRecoveryCodeRepo(pool)


def test_recovery_atomic_double_spend(repo) -> None:
    uid, codes_repo = repo
    plain = recovery_mod.issue_codes(codes_repo, uid)
    assert len(plain) == recovery_mod.RECOVERY_CODE_COUNT
    code = plain[0]
    assert recovery_mod.try_spend_code(codes_repo, uid, code)
    assert not recovery_mod.try_spend_code(codes_repo, uid, code)
    assert codes_repo.count_unused(uid) == recovery_mod.RECOVERY_CODE_COUNT - 1
