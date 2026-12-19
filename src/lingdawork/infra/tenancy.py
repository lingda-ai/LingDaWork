"""Tenant context for the single-tenant community runtime.

The community edition runs every request under the ``default`` tenant. The
enterprise extension installs a resolver (domain, token claim, or session
lookup) and the rest of the server keeps reading the same context, so tenant
awareness does not fork the request path.

Nothing here enforces isolation yet: routers and repositories keep their
existing ownership checks. The context is the seam an enterprise resolver and
an ACL authorizer plug into.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar, Token
from dataclasses import dataclass
from typing import Any, Protocol

DEFAULT_TENANT_ID = "default"
DEFAULT_TENANT_SLUG = "default"


@dataclass(frozen=True)
class TenantContext:
    """The tenant a request, task, or background job belongs to."""

    tenant_id: str = DEFAULT_TENANT_ID
    tenant_slug: str = DEFAULT_TENANT_SLUG
    user_id: int | None = None
    department_id: str | None = None
    is_tenant_admin: bool = False
    permissions: frozenset[str] = frozenset()
    role_id: str | None = None
    source: str = "default"


_DEFAULT_CONTEXT = TenantContext()
_current: ContextVar[TenantContext] = ContextVar("lingdawork_tenant", default=_DEFAULT_CONTEXT)


def get_tenant_context() -> TenantContext:
    return _current.get()


def current_tenant_id() -> str:
    return _current.get().tenant_id


def set_tenant_context(context: TenantContext) -> Token[TenantContext]:
    """Bind ``context`` to the current async task; caller must reset the token."""
    return _current.set(context)


def reset_tenant_context(token: Token[TenantContext]) -> None:
    _current.reset(token)


@contextmanager
def use_tenant(
    tenant: TenantContext | str,
    *,
    user_id: int | None = None,
    department_id: str | None = None,
    is_tenant_admin: bool = False,
    permissions: frozenset[str] | set[str] | tuple[str, ...] = frozenset(),
    role_id: str | None = None,
    source: str = "explicit",
) -> Iterator[TenantContext]:
    """Run a block under ``tenant`` and always restore the previous context."""
    if isinstance(tenant, str):
        context = TenantContext(
            tenant_id=tenant,
            tenant_slug=tenant,
            user_id=user_id,
            department_id=department_id,
            is_tenant_admin=is_tenant_admin,
            permissions=frozenset(permissions),
            role_id=role_id,
            source=source,
        )
    else:
        context = tenant
    token = set_tenant_context(context)
    try:
        yield context
    finally:
        reset_tenant_context(token)


class TenantResolver(Protocol):
    """Resolve the tenant for an incoming request."""

    async def resolve(self, request: Any) -> TenantContext | None: ...


class DefaultTenantResolver:
    """Community resolver: everything belongs to ``default``."""

    async def resolve(self, request: Any) -> TenantContext:
        return _DEFAULT_CONTEXT
