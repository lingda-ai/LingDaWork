"""Audit log table access."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from lingdawork.infra.db.pool import DatabasePool
from lingdawork.infra.db.repos._base import DbRow, map_rows, now_ts
from lingdawork.infra.tenancy import current_tenant_id

ACTOR_SYSTEM = "_system"
ACTOR_ADMIN = "_admin"
AuditSink = Callable[[dict[str, Any]], None]

_log = logging.getLogger(__name__)


@dataclass(frozen=True)
class AuditRow:
    id: int
    ts: int
    actor: str | None
    action: str
    target: str | None
    payload: str | None
    tenant_id: str = "default"

    @classmethod
    def from_row(cls, r: DbRow) -> AuditRow:
        return cls(
            id=r["id"],
            ts=r["ts"],
            actor=r["actor"],
            action=r["action"],
            target=r["target"],
            payload=r["payload"],
            tenant_id=str(r["tenant_id"] or "default"),
        )


class AuditRepo:
    def __init__(self, db: DatabasePool) -> None:
        self._db = db
        self._sink: AuditSink | None = None

    def set_sink(self, sink: AuditSink | None) -> None:
        """Install an optional append-only sink (for example an enterprise hash chain).

        The sink runs after the community row is committed and must never make the
        primary audit write fail. A broken sink is logged and skipped.
        """
        self._sink = sink

    def write(
        self,
        *,
        actor: str | None,
        action: str,
        target: str | None = None,
        payload: str | None = None,
        tenant_id: str | None = None,
    ) -> None:
        event = {
            "ts": now_ts(),
            "actor": actor,
            "action": action,
            "target": target,
            "payload": payload or None,
            "tenant_id": tenant_id or current_tenant_id(),
        }
        with self._db.transaction() as conn:
            conn.execute(
                "INSERT INTO audit_log(ts, actor, action, target, payload, tenant_id) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    event["ts"],
                    event["actor"],
                    event["action"],
                    event["target"],
                    event["payload"],
                    event["tenant_id"],
                ),
            )
        if self._sink is not None:
            try:
                self._sink(event)
            except Exception:
                _log.exception("audit sink failed for action=%s", action)

    def system_event(
        self,
        action: str,
        target: str | None = None,
        payload: str | None = None,
    ) -> None:
        """Write an audit event with actor = ``_system``."""
        self.write(actor=ACTOR_SYSTEM, action=action, target=target, payload=payload)

    def admin_event(
        self,
        action: str,
        target: str | None = None,
        payload: str | None = None,
    ) -> None:
        """Write an audit event with actor = ``_admin``."""
        self.write(actor=ACTOR_ADMIN, action=action, target=target, payload=payload)

    def user_event(
        self,
        username: str,
        action: str,
        target: str | None = None,
        payload: str | None = None,
    ) -> None:
        """Write an audit event with actor = username."""
        self.write(actor=username, action=action, target=target, payload=payload)

    def query(
        self,
        *,
        since: int | None = None,
        actor: str | None = None,
        action: str | None = None,
        limit: int = 100,
        tenant_id: str | None = None,
    ) -> list[AuditRow]:
        conditions: list[str] = []
        params: list[object] = []
        scope = tenant_id if tenant_id is not None else current_tenant_id()
        if scope != "*":
            conditions.append("tenant_id = ?")
            params.append(scope)
        if since is not None:
            conditions.append("ts >= ?")
            params.append(since)
        if actor is not None:
            conditions.append("actor = ?")
            params.append(actor)
        if action is not None:
            conditions.append("action = ?")
            params.append(action)
        sql = "SELECT * FROM audit_log"
        if conditions:
            sql += " WHERE " + " AND ".join(conditions)
        sql += " ORDER BY ts DESC LIMIT ?"
        params.append(limit)
        with self._db.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return map_rows(rows, AuditRow)

    def delete_before(self, cutoff_ts: int, *, tenant_id: str | None = None) -> int:
        """Delete audit rows older than ``cutoff_ts``. Returns deleted count."""
        scope = tenant_id if tenant_id is not None else current_tenant_id()
        with self._db.transaction() as conn:
            if scope == "*":
                cursor = conn.execute("DELETE FROM audit_log WHERE ts < ?", (cutoff_ts,))
            else:
                cursor = conn.execute(
                    "DELETE FROM audit_log WHERE ts < ? AND tenant_id = ?",
                    (cutoff_ts, scope),
                )
        return int(cursor.rowcount or 0)
