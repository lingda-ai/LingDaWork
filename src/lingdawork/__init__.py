"""LingDaWork — self-hosted multi-user, multi-agent AI workbench."""

from __future__ import annotations

import os

_ENV_NEW_PREFIX = "LINGDAWORK_"
_ENV_LEGACY_PREFIX = "OCTOP_"


def sync_env_aliases() -> None:
    """Mirror ``LINGDAWORK_*`` and legacy ``OCTOP_*`` environment variables.

    The upstream runtime libraries (octop-harness / octop-memory /
    octop-gateway / octop-browser) and community plugins keep reading
    ``OCTOP_*`` names, while LingDaWork operators use ``LINGDAWORK_*``.
    Mirroring both directions keeps either spelling working, including values
    loaded later from ``<home>/env``.
    """
    for key in tuple(os.environ):
        if key.startswith(_ENV_NEW_PREFIX):
            legacy = _ENV_LEGACY_PREFIX + key[len(_ENV_NEW_PREFIX) :]
            os.environ.setdefault(legacy, os.environ[key])
        elif key.startswith(_ENV_LEGACY_PREFIX):
            modern = _ENV_NEW_PREFIX + key[len(_ENV_LEGACY_PREFIX) :]
            os.environ.setdefault(modern, os.environ[key])


sync_env_aliases()

from lingdawork.infra.utils.httpx_proxy import install_httpx_cidr_no_proxy  # noqa: E402

__version__ = "0.1.0"

# httpx 0.28 treats NO_PROXY CIDR as an exact IP (see issue #1347). Patch once
# at import so CLI, ``lingdawork run``, and in-process harness clients all honor it.
install_httpx_cidr_no_proxy()
