"""Bind the resolved tenant to the request task.

Runs inside JWT authentication so ``request.state.lingdawork_user`` is already
available to the resolver. The community resolver always returns ``default``;
the enterprise resolver maps the authenticated user to a membership and accepts
``X-LingDaWork-Tenant`` only for tenants the user actually belongs to.
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Request

from lingdawork.infra.extensions import extension_registry
from lingdawork.infra.tenancy import TenantContext, use_tenant

_INSTALL_ATTR = "_lingdawork_tenant_context_installed"
logger = logging.getLogger(__name__)


def install(app: Any, server: Any) -> None:
    del server
    if getattr(app, _INSTALL_ATTR, False):
        return
    setattr(app, _INSTALL_ATTR, True)

    @app.middleware("http")  # type: ignore[untyped-decorator]
    async def _tenant_context(
        request: Request,
        call_next: Callable[[Request], Awaitable[Any]],
    ) -> Any:
        context = TenantContext()
        if request.url.path.startswith("/api/"):
            resolver = extension_registry().tenant_resolver
            try:
                resolved = await resolver.resolve(request)
            except Exception:
                logger.exception("tenant resolver failed for %s", request.url.path)
                resolved = None
            if resolved is not None:
                context = resolved
        request.state.lingdawork_tenant = context
        with use_tenant(context):
            response = await call_next(request)
        response.headers["X-LingDaWork-Tenant"] = context.tenant_id
        return response
