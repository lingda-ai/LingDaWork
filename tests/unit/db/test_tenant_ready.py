"""Tenant-ready baseline: columns, defaults, indexes, and context scoping."""

from __future__ import annotations

from pathlib import Path

from lingdawork.infra.db.migrate import run_migrations
from lingdawork.infra.db.pool import SqlitePool
from lingdawork.infra.db.repos.agents import AgentRepo
from lingdawork.infra.db.repos.audit import AuditRepo
from lingdawork.infra.db.repos.connectors import ConnectorRepo
from lingdawork.infra.db.repos.cron import CronJobRepo
from lingdawork.infra.db.repos.knowledge import KnowledgeRepo
from lingdawork.infra.db.repos.sessions import SessionRepo
from lingdawork.infra.db.repos.skill_packages import SkillPackageRepo
from lingdawork.infra.db.repos.threads import ThreadRepo
from lingdawork.infra.db.repos.users import UserRepo
from lingdawork.infra.policy import CommunityAuthorizer, ResourceRef
from lingdawork.infra.tenancy import TenantContext, use_tenant


def _db(tmp_path: Path) -> SqlitePool:
    pool = SqlitePool(tmp_path / "tenant.db")
    run_migrations(pool)
    return pool


def test_tenant_columns_and_indexes_exist(tmp_path: Path) -> None:
    db = _db(tmp_path)
    with db.connect() as conn:
        for table in ("agents", "threads", "knowledge_bases", "connectors", "audit_log"):
            columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}
            assert "tenant_id" in columns, table
        indexes = {
            row["name"]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type = 'index'")
        }
        assert "idx_audit_log_tenant" in indexes
        assert "idx_agents_tenant" in indexes


def test_legacy_insert_gets_default_tenant(tmp_path: Path) -> None:
    db = _db(tmp_path)
    with db.connect() as conn:
        conn.execute("INSERT INTO audit_log(ts, actor, action) VALUES (1, 'legacy', 'auth.login')")
        row = conn.execute("SELECT tenant_id FROM audit_log WHERE actor = 'legacy'").fetchone()
    assert row["tenant_id"] == "default"


def test_audit_repo_scopes_by_current_tenant(tmp_path: Path) -> None:
    repo = AuditRepo(_db(tmp_path))
    repo.write(actor="alice", action="agent.create", target="agent:1")

    with use_tenant("acme"):
        repo.write(actor="bob", action="agent.create", target="agent:2")
        acme_rows = repo.query()
        assert [row.actor for row in acme_rows] == ["bob"]

    default_rows = repo.query()
    assert [row.actor for row in default_rows] == ["alice"]
    assert default_rows[0].tenant_id == "default"


def test_community_authorizer_tenant_and_owner_rules() -> None:
    authorizer = CommunityAuthorizer()
    context = TenantContext(tenant_id="acme", user_id=7)

    other_tenant = ResourceRef("agent", "a1", tenant_id="other", owner_id=7)
    assert authorizer.authorize(context, "read", other_tenant) is False

    owned = ResourceRef("agent", "a2", tenant_id="acme", owner_id=7)
    assert authorizer.authorize(context, "write", owned) is True

    shared = ResourceRef("agent", "a3", tenant_id="acme", owner_id=9, visibility="team")
    assert authorizer.authorize(context, "read", shared) is True
    assert authorizer.authorize(context, "write", shared) is False

    admin = TenantContext(tenant_id="acme", user_id=1, is_tenant_admin=True)
    assert authorizer.authorize(admin, "write", shared) is True


def test_agent_repo_is_tenant_scoped(tmp_path: Path) -> None:
    db = _db(tmp_path)
    user_id = UserRepo(db).create(username="alice", password_hash="h", role="user")
    repo = AgentRepo(db)

    with use_tenant("acme"):
        repo.create(agent_id="agent-acme", user_id=user_id, name="acme-bot")
        assert repo.get("agent-acme") is not None
        assert [row.agent_id for row in repo.list_all()] == ["agent-acme"]

    assert repo.get("agent-acme") is None
    assert repo.list_all() == []

    repo.create(agent_id="agent-default", user_id=user_id, name="default-bot")
    with use_tenant("acme"):
        repo.set_enabled("agent-default", False)
        assert repo.get("agent-default") is None


def test_thread_repo_is_tenant_scoped(tmp_path: Path) -> None:
    db = _db(tmp_path)
    user_id = UserRepo(db).create(username="alice", password_hash="h", role="user")
    agents = AgentRepo(db)
    threads = ThreadRepo(db)
    with use_tenant("acme"):
        agents.create(agent_id="agent-thread", user_id=user_id, name="bot")
        threads.insert(
            thread_id="thread-acme",
            agent_id="agent-thread",
            user_id=user_id,
            channel_type="web",
            session_key="web:alice",
        )
        assert threads.get("thread-acme") is not None
        assert threads.list_ids_for_agent("agent-thread") == {"thread-acme"}

    assert threads.get("thread-acme") is None
    assert threads.list_by_agent(agent_id="agent-thread") == []


def test_knowledge_repo_is_tenant_scoped(tmp_path: Path) -> None:
    db = _db(tmp_path)
    user_id = UserRepo(db).create(username="alice", password_hash="h", role="user")
    repo = KnowledgeRepo(db)

    with use_tenant("acme"):
        base = repo.create_base(owner_user_id=user_id, name="Acme KB")
        repo.create_document(
            kb_id=base.id,
            filename="readme.md",
            content_type="text/markdown",
            byte_size=12,
        )
        assert repo.get_base(base.id) is not None
        assert len(repo.list_documents(base.id)) == 1

    assert repo.get_base(base.id) is None
    assert repo.list_all() == []


def test_connector_and_cron_repos_are_tenant_scoped(tmp_path: Path) -> None:
    db = _db(tmp_path)
    user_id = UserRepo(db).create(username="alice", password_hash="h", role="user")
    connectors = ConnectorRepo(db)
    cron = CronJobRepo(db)

    with use_tenant("acme"):
        AgentRepo(db).create(agent_id="agent-acme", user_id=user_id, name="acme-bot")
        connectors.create(
            instance_id="conn-acme",
            user_id=user_id,
            kind="notion",
            display_name="Notion",
            mcp_server_name="notion",
        )
        cron.create(
            cron_id="cron-acme",
            agent_id="agent-acme",
            user_id=user_id,
            trigger="0 9 * * *",
            prompt="hello",
            session_key="web:alice",
        )
        assert connectors.get("conn-acme") is not None
        assert cron.get("cron-acme") is not None

    assert connectors.get("conn-acme") is None
    assert cron.get("cron-acme") is None


def test_skill_package_repo_is_tenant_scoped(tmp_path: Path) -> None:
    db = _db(tmp_path)
    repo = SkillPackageRepo(db)

    with use_tenant("acme"):
        repo.create(id="pkg-acme", name="Acme Skills", created_by="alice")
        assert repo.get("pkg-acme") is not None

    assert repo.get("pkg-acme") is None
    assert repo.list_all() == []


def test_session_key_unique_per_tenant(tmp_path: Path) -> None:
    db = _db(tmp_path)
    user_id = UserRepo(db).create(username="alice", password_hash="h", role="user")
    agents = AgentRepo(db)

    agents.create(agent_id="agent-default", user_id=user_id, name="default-bot")
    with db.connect() as conn:
        conn.execute(
            "INSERT INTO sessions(session_key, agent_id, user_id, channel_type, "
            "chat_type, thread_id, updated_at, tenant_id) "
            "VALUES ('web:alice', 'agent-default', ?, 'web', 'dm', 't-default', 1, 'default')",
            (user_id,),
        )

    with use_tenant("acme"):
        agents.create(agent_id="agent-acme", user_id=user_id, name="acme-bot")
        with db.connect() as conn:
            conn.execute(
                "INSERT INTO sessions(session_key, agent_id, user_id, channel_type, "
                "chat_type, thread_id, updated_at, tenant_id) "
                "VALUES ('web:alice', 'agent-acme', ?, 'web', 'dm', 't-acme', 1, 'acme')",
                (user_id,),
            )
        assert SessionRepo(db).get("web:alice").thread_id == "t-acme"

    assert SessionRepo(db).get("web:alice").thread_id == "t-default"
