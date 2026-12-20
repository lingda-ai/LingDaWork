"""Opt-in Prometheus text metrics.

The endpoint is disabled unless ``LINGDAWORK_METRICS_TOKEN`` is set. Prometheus
can scrape it with a bearer token; the endpoint deliberately exposes only
low-cardinality process counters, never user, agent or tenant identifiers.
"""

from __future__ import annotations

import os
import secrets
import time
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Response

from lingdawork import __version__
from lingdawork.api.deps import get_server
from lingdawork.infra.metrics import METRICS

router = APIRouter()

_TOKEN_ENV = "LINGDAWORK_METRICS_TOKEN"


def _configured_token() -> str:
    return os.environ.get(_TOKEN_ENV, "").strip()


def _require_bearer(authorization: str | None) -> None:
    token = _configured_token()
    if not token:
        # Hide the endpoint entirely until an operator opts in.
        raise HTTPException(status_code=404)
    scheme, _, supplied = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not secrets.compare_digest(supplied.strip(), token):
        raise HTTPException(
            status_code=401,
            detail="invalid metrics token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def _text_metric(name: str, value: int | float, help_text: str, metric_type: str) -> list[str]:
    return [
        f"# HELP {name} {help_text}",
        f"# TYPE {name} {metric_type}",
        f"{name} {value}",
    ]


def _render(server: Any) -> str:
    if server.app_runtime is not None:
        METRICS.set("agent_active", len(server.app_runtime.agent_registry.list_rows()))
    snapshot = METRICS.snapshot()
    started_at = getattr(server, "_started_at", None)
    uptime = max(0, int(time.time()) - started_at) if started_at else 0

    lines: list[str] = []
    lines += _text_metric(
        "lingdawork_messages_total", snapshot["messages_total"], "Messages processed.", "counter"
    )
    lines += _text_metric(
        "lingdawork_stream_errors_total",
        snapshot["stream_errors_total"],
        "Streaming response errors.",
        "counter",
    )
    lines += _text_metric(
        "lingdawork_cron_runs_total", snapshot["cron_runs_total"], "Cron runs started.", "counter"
    )
    lines += _text_metric(
        "lingdawork_cron_errors_total",
        snapshot["cron_errors_total"],
        "Cron runs that failed.",
        "counter",
    )
    lines += _text_metric(
        "lingdawork_usage_record_failed_total",
        snapshot["usage_record_failed"],
        "Usage records that failed to persist.",
        "counter",
    )
    lines += _text_metric(
        "lingdawork_agent_active", snapshot["agent_active"], "Agents currently registered.", "gauge"
    )
    lines += _text_metric(
        "lingdawork_database_bound",
        1 if server.database_bound else 0,
        "Whether the control-plane database is bound.",
        "gauge",
    )
    lines += _text_metric(
        "lingdawork_process_uptime_seconds", uptime, "Process uptime in seconds.", "gauge"
    )
    lines += [
        "# HELP lingdawork_build_info Build version information.",
        "# TYPE lingdawork_build_info gauge",
        f'lingdawork_build_info{{version="{__version__}"}} 1',
    ]
    return "\n".join(lines) + "\n"


@router.get("", summary="Prometheus metrics")
async def metrics(
    authorization: str | None = Header(default=None),
    server: Any = Depends(get_server),
) -> Response:
    _require_bearer(authorization)
    return Response(
        content=_render(server),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )
