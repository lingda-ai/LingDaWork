"""Cross-replica lease for one proactive-care push per agent."""

from __future__ import annotations

import uuid

from lingdawork.infra.db.lease import claim_lease_sql, release_lease_sql
from lingdawork.infra.db.pool import DatabasePool
from lingdawork.infra.db.repos._base import tenant_arg

CARE_LEASE_SECONDS = 600


class CareLeaseRepo:
    def __init__(self, db: DatabasePool) -> None:
        self._db = db

    def claim(self, agent_id: str, *, owner: str, token: str | None = None) -> str | None:
        """Return the lease token when this replica won the push slot."""
        lease_token = token or uuid.uuid4().hex
        with self._db.transaction() as conn:
            if self._db.dialect == "postgresql":
                conn.execute(
                    "INSERT INTO proactive_care_leases(tenant_id, agent_id) "
                    "VALUES (?, ?) ON CONFLICT (tenant_id, agent_id) DO NOTHING",
                    (tenant_arg(), agent_id),
                )
            else:
                conn.execute(
                    "INSERT OR IGNORE INTO proactive_care_leases(tenant_id, agent_id) "
                    "VALUES (?, ?)",
                    (tenant_arg(), agent_id),
                )
            sql = claim_lease_sql(
                self._db.dialect,
                table="proactive_care_leases",
                id_column="agent_id",
                owner_column="owner",
                token_column="token",
                until_column="until",
                predicate="AND tenant_id = ?",
            )
            row = conn.execute(
                sql,
                (owner, lease_token, CARE_LEASE_SECONDS, agent_id, tenant_arg()),
            ).fetchone()
        return lease_token if row is not None else None

    def release(self, agent_id: str, *, token: str) -> None:
        sql = release_lease_sql(
            table="proactive_care_leases",
            id_column="agent_id",
            owner_column="owner",
            token_column="token",
            until_column="until",
            predicate="AND tenant_id = ?",
        )
        with self._db.transaction() as conn:
            conn.execute(sql, (agent_id, token, tenant_arg()))
