"""Shared workspace helpers (not route handlers)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

from octop_harness.backends.workspace import BackendWorkspace

from lingdawork.api.common.agent import require_agent_owner_row, require_agent_row
from lingdawork.infra.authorization import resource_decision
from lingdawork.infra.errors import ErrorCode, LingDaWorkError
from lingdawork.infra.policy import ResourceRef
from lingdawork.infra.tenancy import current_tenant_id
from lingdawork.infra.utils.read_content import coerce_read_content

if TYPE_CHECKING:
    from octop_harness import HarnessAgent

__all__ = [
    "coerce_read_content",
    "file_info_to_dict",
    "reanchor_entry_path",
    "require_agent_owner_row",
    "require_agent_row",
    "require_agent_workspace",
    "require_running_agent",
    "require_running_workspace",
    "workspace_api_path",
]


def require_running_agent(server: Any, agent_id: str) -> HarnessAgent:
    """Return the live harness agent or raise not-running / not-found errors."""
    assert server.app_runtime is not None
    return cast("HarnessAgent", server.app_runtime.agent_registry.get_agent(agent_id))


def _workspace_resource_id(agent_id: str, path: str | None) -> str:
    clean = (path or ".").replace("\\", "/").strip()
    if not clean:
        clean = "."
    if not clean.startswith("/"):
        clean = "/" + clean
    return f"{agent_id}:{clean}"


def assert_workspace_path_access(
    agent_id: str,
    path: str | None,
    *,
    action: str,
    user: Any,
    server: Any,
) -> bool | None:
    """Ask the installed authorizer about a concrete workspace path.

    ``None`` keeps the legacy agent owner/shared check. An explicit deny raises
    even when the caller owns the agent, which lets enterprise ACLs protect a
    sensitive file inside a shared workspace.
    """
    row = None
    runtime = getattr(server, "app_runtime", None)
    registry = getattr(runtime, "agent_registry", None) if runtime is not None else None
    if registry is not None:
        get_row = getattr(registry, "get_row", None)
        if callable(get_row):
            row = get_row(agent_id)
    decision = resource_decision(
        action,
        ResourceRef(
            resource_type="workspace",
            resource_id=_workspace_resource_id(agent_id, path),
            tenant_id=current_tenant_id(),
            owner_id=getattr(row, "user_id", None),
            visibility="private",
        ),
        user_id=int(user.id),
        is_admin=bool(getattr(user, "is_admin", False)),
    )
    if decision is False:
        raise LingDaWorkError(ErrorCode.FORBIDDEN, "workspace path denied by ACL")
    return decision


async def require_running_workspace(
    agent_id: str,
    *,
    user: Any,
    as_user: int | None,
    server: Any,
    owner_only: bool = False,
    path: str | None = None,
    action: str = "read",
) -> BackendWorkspace:
    """Auth-checked :class:`BackendWorkspace` for a running agent.

    PATCH /agents triggers a background ``arebuild_agent`` that briefly
    removes the live harness handle while the DB row still says ``running``.
    Workspace file I/O does not need the compiled graph, so during that
    window we fall back to :meth:`AgentManager.workspace_for_agent`.
    Stopped / failed agents still raise — the fallback is only for the
    rebuild gap, not a way to edit a stopped workspace through this helper.
    """
    checker = require_agent_owner_row if owner_only else require_agent_row
    row = checker(agent_id, user=user, as_user=as_user, server=server)
    if path is not None:
        assert_workspace_path_access(
            agent_id, path, action=action, user=user, server=server
        )
    try:
        return require_running_agent(server, agent_id).workspace
    except LingDaWorkError as exc:
        if exc.code is not ErrorCode.AGENT_NOT_RUNNING:
            raise
        state = str(getattr(row, "last_state", "") or "").strip().lower()
        if state != "running":
            raise
        assert server.app_runtime is not None
        fallback = server.app_runtime.agent_registry.workspace_for_agent(agent_id)
        if fallback is None:
            raise
        return cast("BackendWorkspace", fallback)


async def require_agent_workspace(
    agent_id: str,
    *,
    user: Any,
    server: Any,
    as_user: int | None = None,
    owner_only: bool = False,
    path: str | None = None,
    action: str = "read",
) -> BackendWorkspace:
    """Auth-checked workspace even when the agent is stopped.

    Used for display files (e.g. expert avatar) that must work from the
    experts list without requiring a running harness handle, and for chat
    artifact preview/download after a team member has finished a turn.
    """
    checker = require_agent_owner_row if owner_only else require_agent_row
    checker(agent_id, user=user, as_user=as_user, server=server)
    if path is not None:
        assert_workspace_path_access(
            agent_id, path, action=action, user=user, server=server
        )
    assert server.app_runtime is not None
    workspace = server.app_runtime.agent_registry.workspace_for_agent(agent_id)
    if workspace is None:
        raise LingDaWorkError(ErrorCode.AGENT_NOT_FOUND, f"agent {agent_id!r} not found")
    return cast("BackendWorkspace", workspace)


def workspace_api_path(raw: str) -> str:
    """Map dashboard ``/`` / ``/foo`` paths to workspace-relative fragments for I/O."""
    text = raw.strip().replace("\\", "/")
    if not text or text == "/":
        return "."
    return text.lstrip("/")


def reanchor_entry_path(entry_path: str, *, parent: str) -> str:
    """Anchor a single-level listing entry under *parent* (the requested dir).

    A directory listing only carries entry names, so the dashboard must get
    ``{requested}/{name}`` back — otherwise a backend that presents longer
    paths yields keys the workspace API cannot resolve on the next request.
    """
    name = entry_path.strip().replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]
    base = parent.strip().replace("\\", "/").rstrip("/")
    if base in ("", "."):
        return name
    return f"{base}/{name}" if name else base


def file_info_to_dict(info: Any) -> dict[str, Any]:
    """Coerce a ``FileInfo`` TypedDict into a JSON-friendly dict."""
    if isinstance(info, dict):
        path = info.get("path")
        is_dir = info.get("is_dir")
        size = info.get("size")
        modified_at = info.get("modified_at")
    else:
        path = getattr(info, "path", None)
        is_dir = getattr(info, "is_dir", None)
        size = getattr(info, "size", None)
        modified_at = getattr(info, "modified_at", None)
    out: dict[str, Any] = {"path": path}
    if is_dir is not None:
        out["is_dir"] = bool(is_dir)
    if size is not None:
        out["size"] = int(size)
    if modified_at is not None:
        out["modified_at"] = modified_at
    return out
