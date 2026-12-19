"""Single authorization seam for core services and HTTP routes.

``True`` means an explicit allow, ``False`` an explicit deny, and ``None`` means
no rule matched so the caller keeps its legacy owner/visibility check.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from lingdawork.infra.extensions import extension_registry
from lingdawork.infra.policy import ResourceRef
from lingdawork.infra.tenancy import TenantContext, get_tenant_context


def resource_decision(
    action: str,
    resource: ResourceRef,
    *,
    context: TenantContext | None = None,
    user_id: int | None = None,
    is_admin: bool = False,
    department_id: str | None = None,
) -> bool | None:
    current = context or get_tenant_context()
    if current.user_id is None and user_id is not None:
        current = replace(
            current,
            user_id=user_id,
            is_tenant_admin=bool(is_admin),
            department_id=department_id or current.department_id,
        )
    authorizer = extension_registry().authorizer
    evaluate = getattr(authorizer, "evaluate", None)
    if callable(evaluate):
        decision = evaluate(current, action, resource)
        if decision == "allow":
            return True
        if decision == "deny":
            return False
        return None
    allowed: Any = authorizer.authorize(current, action, resource)
    return True if allowed else None
