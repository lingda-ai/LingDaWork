"""The request task is bound to the resolver's tenant."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient

from lingdawork.api.middleware import tenant_context
from lingdawork.infra.tenancy import TenantContext, current_tenant_id


class _Resolver:
    def __init__(self, context: TenantContext | None = None) -> None:
        self.context = context or TenantContext(tenant_id="acme", tenant_slug="acme")

    async def resolve(self, request: Any) -> TenantContext | None:
        del request
        return self.context


class _Broken:
    async def resolve(self, request: Any) -> TenantContext | None:
        del request
        raise RuntimeError("directory down")


def _app(monkeypatch: Any, resolver: Any) -> FastAPI:
    monkeypatch.setattr(
        tenant_context, "extension_registry", lambda: SimpleNamespace(tenant_resolver=resolver)
    )
    app = FastAPI()
    tenant_context.install(app, None)

    @app.get("/api/who")
    async def who() -> dict[str, str]:
        return {"tenant": current_tenant_id()}

    return app


def test_request_is_bound_to_resolved_tenant(monkeypatch: Any) -> None:
    client = TestClient(_app(monkeypatch, _Resolver()))
    response = client.get("/api/who")
    assert response.json() == {"tenant": "acme"}
    assert response.headers["X-LingDaWork-Tenant"] == "acme"


def test_resolver_failure_falls_back_to_default(monkeypatch: Any) -> None:
    client = TestClient(_app(monkeypatch, _Broken()))
    response = client.get("/api/who")
    assert response.json() == {"tenant": "default"}
    assert response.headers["X-LingDaWork-Tenant"] == "default"
