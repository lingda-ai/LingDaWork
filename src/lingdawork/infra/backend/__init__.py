"""Agent backend configuration — LingDaWork DB rows → harness specs + probes.

- :mod:`adapter` — ``storage_backends`` row → harness spec (no I/O)
- :mod:`resolver` — agent config ``named`` / ``composite`` expansion
- :mod:`probe` — admin connectivity checks (delegates round-trip to octop-harness)
"""

from lingdawork.infra.backend.adapter import row_to_backend_spec
from lingdawork.infra.backend.probe import probe_storage_backend
from lingdawork.infra.backend.resolver import default_agent_backend_spec, resolve_agent_backend_spec

__all__ = [
    "default_agent_backend_spec",
    "probe_storage_backend",
    "resolve_agent_backend_spec",
    "row_to_backend_spec",
]
