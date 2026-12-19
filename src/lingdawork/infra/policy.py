"""Resource authorization seam.

Routers keep their existing checks in the community edition. This module gives
the enterprise extension one place to replace those checks with RBAC + ACL +
department scope, without sprinkling edition branches through the API layer.

The default authorizer is intentionally conservative and only understands the
fields the community schema already has: tenant, owner, visibility.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from lingdawork.infra.tenancy import TenantContext

READ_ACTIONS = frozenset({"read", "list", "search", "download"})
WRITE_ACTIONS = frozenset({"write", "create", "update", "delete", "use", "admin"})


@dataclass(frozen=True)
class ResourceRef:
    """The smallest description an authorizer needs about a resource."""

    resource_type: str
    resource_id: str
    tenant_id: str | None = None
    owner_id: int | None = None
    visibility: str = "private"  # private | team | tenant
    department_id: str | None = None
    attributes: dict[str, Any] | None = None


class Authorizer(Protocol):
    def authorize(
        self,
        context: TenantContext,
        action: str,
        resource: ResourceRef,
    ) -> bool: ...


class CommunityAuthorizer:
    """Tenant + owner + visibility checks for the community edition."""

    def authorize(
        self,
        context: TenantContext,
        action: str,
        resource: ResourceRef,
    ) -> bool:
        if resource.tenant_id is not None and resource.tenant_id != context.tenant_id:
            return False
        if context.is_tenant_admin:
            return True
        if resource.owner_id is not None and resource.owner_id == context.user_id:
            return True
        if action in READ_ACTIONS and resource.visibility in {"team", "tenant"}:
            return True
        if action in WRITE_ACTIONS:
            return False
        return action in READ_ACTIONS and resource.visibility == "tenant"


class AllowAllAuthorizer:
    """Explicit no-op authorizer for tests and trusted internal calls."""

    def authorize(
        self,
        context: TenantContext,
        action: str,
        resource: ResourceRef,
    ) -> bool:
        return True
