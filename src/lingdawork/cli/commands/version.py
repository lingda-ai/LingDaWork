"""lingdawork version command."""

from __future__ import annotations

import click


@click.command("version")
def version() -> None:
    """Show the installed lingdawork version."""
    try:
        from importlib.metadata import version as _v

        v = _v("lingdawork")
    except Exception:
        v = "unknown"
    click.echo(f"lingdawork v{v}")
