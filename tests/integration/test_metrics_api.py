"""Prometheus metrics endpoint contract."""

from __future__ import annotations

from typing import Any

TOKEN_ENV = "LINGDAWORK_METRICS_TOKEN"


async def test_metrics_is_hidden_without_token(env_admin_alice: Any, monkeypatch: Any) -> None:
    client, _srv, _admin_auth, _alice_auth = env_admin_alice
    monkeypatch.delenv(TOKEN_ENV, raising=False)
    response = await client.get("/api/metrics")
    assert response.status_code == 404


async def test_metrics_requires_the_configured_bearer(
    env_admin_alice: Any, monkeypatch: Any
) -> None:
    client, _srv, _admin_auth, _alice_auth = env_admin_alice
    monkeypatch.setenv(TOKEN_ENV, "prom-scrape-token")

    missing = await client.get("/api/metrics")
    assert missing.status_code == 401
    assert missing.headers["www-authenticate"] == "Bearer"

    wrong = await client.get("/api/metrics", headers={"Authorization": "Bearer wrong"})
    assert wrong.status_code == 401


async def test_metrics_returns_prometheus_text(env_admin_alice: Any, monkeypatch: Any) -> None:
    client, _srv, _admin_auth, _alice_auth = env_admin_alice
    monkeypatch.setenv(TOKEN_ENV, "prom-scrape-token")

    response = await client.get(
        "/api/metrics", headers={"Authorization": "Bearer prom-scrape-token"}
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    body = response.text
    assert "# TYPE lingdawork_messages_total counter" in body
    assert "# TYPE lingdawork_agent_active gauge" in body
    assert "lingdawork_database_bound 1" in body
    assert 'lingdawork_build_info{version="0.1.0"} 1' in body
