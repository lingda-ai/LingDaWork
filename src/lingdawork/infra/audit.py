"""Audit sink seam.

The community edition writes the existing ``audit_log`` row. The enterprise
extension can replace the sink with a hash-chained, tamper-evident writer and
fan out to a SIEM, while callers keep emitting the same event shape.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Protocol

from lingdawork.infra.db.repos.audit import AuditRepo
from lingdawork.infra.tenancy import current_tenant_id


@dataclass(frozen=True)
class AuditEvent:
    action: str
    actor: str | None = None
    target: str | None = None
    result: str = "ok"
    tenant_id: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    resource_type: str | None = None
    resource_id: str | None = None

    def resolved_tenant_id(self) -> str:
        return self.tenant_id or current_tenant_id()


class AuditSink(Protocol):
    def write(self, event: AuditEvent) -> None: ...


class DatabaseAuditSink:
    """Default sink: one row in ``audit_log``."""

    def __init__(self, repo: AuditRepo) -> None:
        self._repo = repo

    def write(self, event: AuditEvent) -> None:
        self._repo.write(
            actor=event.actor,
            action=event.action,
            target=event.target,
            payload=json.dumps(event.payload, ensure_ascii=False) if event.payload else None,
            tenant_id=event.resolved_tenant_id(),
        )


class NullAuditSink:
    """Drop events. Useful for tests that do not provision a database."""

    def write(self, event: AuditEvent) -> None:
        return None
