"""Filesystem layout for ``~/.lingdawork/`` (legacy ``~/.octop/`` is honoured)."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

HOME_DIRNAME = ".lingdawork"
LEGACY_HOME_DIRNAME = ".octop"
DB_FILENAME = "lingdawork.db"
LEGACY_DB_FILENAME = "octop.db"
LOGIN_FILENAME = "lingdawork-login.txt"
LEGACY_LOGIN_FILENAME = "octop-login.txt"


def is_single_path_segment(name: str) -> bool:
    """True when *name* cannot escape a parent directory on any platform."""
    if not name or name in {".", ".."}:
        return False
    return "/" not in name and "\\" not in name and "\x00" not in name


@dataclass(frozen=True)
class PathLayout:
    root: Path

    @classmethod
    def from_env(cls) -> PathLayout:
        """Resolve install root from ``LINGDAWORK_HOME``, then ``OCTOP_HOME``.

        When neither variable is set the layout prefers ``~/.lingdawork`` and
        transparently falls back to a pre-existing ``~/.octop`` so installs
        upgraded from upstream Octop keep their data.
        """
        raw = (os.environ.get("LINGDAWORK_HOME") or os.environ.get("OCTOP_HOME") or "").strip()
        if raw:
            return cls(Path(raw).expanduser())
        home = Path.home()
        root = home / HOME_DIRNAME
        if root.exists():
            return cls(root)
        legacy = home / LEGACY_HOME_DIRNAME
        if legacy.exists():
            logger.info("LingDaWork: using legacy data directory %s", legacy)
            return cls(legacy)
        return cls(root)

    @property
    def wizard_password_file(self) -> Path:
        """Initial wizard password file: ``<root>/lingdawork-login.txt``."""
        current = self.root / LOGIN_FILENAME
        legacy = self.root / LEGACY_LOGIN_FILENAME
        if not current.exists() and legacy.exists():
            return legacy
        return current

    @property
    def db(self) -> Path:
        current = self.root / DB_FILENAME
        legacy = self.root / LEGACY_DB_FILENAME
        if not current.exists() and legacy.exists():
            return legacy
        return current

    @property
    def logs_dir(self) -> Path:
        """Structured runtime logs: ``~/.lingdawork/logs/``."""
        return self.root / "logs"

    @property
    def log(self) -> Path:
        return self.logs_dir / "lingdawork.log"

    def ensure_logs_dir(self) -> Path:
        """Create the logs directory and return it."""
        out = self.logs_dir
        out.mkdir(parents=True, exist_ok=True)
        return out

    def ensure_log(self) -> Path:
        """Create the logs directory and return ``lingdawork.log``."""
        self.ensure_logs_dir()
        return self.log

    @property
    def config(self) -> Path:
        return self.root / "config.json"

    @property
    def users_dir(self) -> Path:
        return self.root / "users"

    def user_dir(self, username: str) -> Path:
        """Per-user directory. *username* must be a single path segment."""
        if not is_single_path_segment(username):
            raise ValueError("username must be a single directory name")
        return self.users_dir / username

    @property
    def agents_dir(self) -> Path:
        """Global agents directory: ~/.lingdawork/agents/"""
        return self.root / "agents"

    @property
    def expert_market_dir(self) -> Path:
        """Cached SkillHub expert templates: ``~/.lingdawork/expert_market/``."""
        return self.root / "expert_market"

    @property
    def published_experts_dir(self) -> Path:
        """User-published expert snapshots: ``~/.lingdawork/published_experts/``."""
        return self.root / "published_experts"

    @property
    def skill_packages_dir(self) -> Path:
        """Global skill package content: ``~/.lingdawork/skill-packages/``."""
        return self.root / "skill-packages"

    @property
    def knowledge_dir(self) -> Path:
        """Global knowledge base files: ``~/.lingdawork/knowledge/``."""
        return self.root / "knowledge"

    def agent_workspace(self, agent_id: str) -> Path:
        """Global agent workspace: ~/.lingdawork/agents/<agent_id>/"""
        return self.agents_dir / agent_id

    def ensure_agent_workspace(self, agent_id: str) -> Path:
        """Global agent workspace, mkdir -p."""
        out = self.agent_workspace(agent_id)
        out.mkdir(parents=True, exist_ok=True)
        return out

    def ensure_root(self) -> Path:
        self.root.mkdir(parents=True, exist_ok=True)
        return self.root

    @property
    def plugins_dir(self) -> Path:
        return self.root / "plugins"

    @property
    def themes_dir(self) -> Path:
        """User-installed frontend themes: ``~/.lingdawork/themes/``."""
        return self.root / "themes"

    def ensure_themes_dir(self) -> Path:
        out = self.themes_dir
        out.mkdir(parents=True, exist_ok=True)
        return out

    @property
    def tool_guard_rules_dir(self) -> Path:
        """User-editable command guard rules: ``~/.lingdawork/security/tool_guard/``."""
        return self.root / "security" / "tool_guard"

    @property
    def tool_guard_rules_file(self) -> Path:
        return self.tool_guard_rules_dir / "dangerous_shell_commands.yaml"

    @property
    def backups_dir(self) -> Path:
        """Stored system backup archives: ``~/.lingdawork/backups/``."""
        return self.root / "backups"

    def ensure_backups_dir(self) -> Path:
        out = self.backups_dir
        out.mkdir(parents=True, exist_ok=True)
        return out

    def backup_file(self, filename: str) -> Path:
        """Resolve a backup archive path under :attr:`backups_dir` (basename only)."""
        return self.backups_dir / Path(filename).name

    @property
    def user_avatars_dir(self) -> Path:
        """Uploaded user portraits: ``~/.lingdawork/avatars/users/``."""
        return self.root / "avatars" / "users"

    @property
    def role_avatars_dir(self) -> Path:
        """Uploaded role portraits: ``~/.lingdawork/avatars/roles/``."""
        return self.root / "avatars" / "roles"

    @property
    def group_avatars_dir(self) -> Path:
        """Uploaded user-group portraits: ``~/.lingdawork/avatars/groups/``."""
        return self.root / "avatars" / "groups"

    @property
    def skill_package_avatars_dir(self) -> Path:
        """Uploaded skill-package portraits: ``~/.lingdawork/avatars/skill_packages/``."""
        return self.root / "avatars" / "skill_packages"

    @property
    def knowledge_base_avatars_dir(self) -> Path:
        """Uploaded knowledge-base portraits: ``~/.lingdawork/avatars/knowledge_bases/``."""
        return self.root / "avatars" / "knowledge_bases"

    @property
    def bridge_avatars_dir(self) -> Path:
        """Uploaded Bridge connection portraits: ``~/.lingdawork/avatars/bridge/``."""
        return self.root / "avatars" / "bridge"

    @property
    def ssl_dir(self) -> Path:
        """TLS certificates and ACME account keys: ``~/.lingdawork/ssl/``."""
        return self.root / "ssl"

    def ensure_ssl_dir(self) -> Path:
        out = self.ssl_dir
        out.mkdir(parents=True, exist_ok=True)
        return out

    @property
    def connector_cli_dir(self) -> Path:
        """Per-instance CLI config roots: ``~/.lingdawork/connector-cli/``."""
        return self.root / "connector-cli"

    def connector_cli_instance_dir(self, kind: str, instance_key: str) -> Path:
        """Isolated config dir for one connector CLI instance."""
        safe_kind = Path(kind).name
        safe_key = (
            "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in instance_key)[:80]
            or "default"
        )
        return self.connector_cli_dir / safe_kind / safe_key

    def ensure_connector_cli_instance_dir(self, kind: str, instance_key: str) -> Path:
        out = self.connector_cli_instance_dir(kind, instance_key)
        out.mkdir(parents=True, exist_ok=True)
        return out
