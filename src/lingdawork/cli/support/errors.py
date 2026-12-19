"""CLI error helpers."""

from __future__ import annotations

from typing import NoReturn

import click

from lingdawork.infra.errors import LingDaWorkError


def fail_lingdawork(exc: LingDaWorkError) -> NoReturn:
    click.echo(f"error: {exc.message}", err=True)
    raise SystemExit(1) from exc
