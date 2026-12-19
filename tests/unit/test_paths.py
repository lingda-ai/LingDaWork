"""tests/unit/test_paths.py"""

from __future__ import annotations

from pathlib import Path

from lingdawork.infra.utils.paths import PathLayout


def test_root_paths(tmp_path: Path):
    p = PathLayout(tmp_path / ".lingdawork")
    assert p.root == tmp_path / ".lingdawork"
    assert p.db == tmp_path / ".lingdawork" / "lingdawork.db"
    assert p.logs_dir == tmp_path / ".lingdawork" / "logs"
    assert p.log == tmp_path / ".lingdawork" / "logs" / "lingdawork.log"
    assert p.config == tmp_path / ".lingdawork" / "config.json"
    assert p.wizard_password_file == tmp_path / ".lingdawork" / "lingdawork-login.txt"


def test_log_dir_creation(tmp_path: Path):
    p = PathLayout(tmp_path / ".lingdawork")
    assert not (tmp_path / ".lingdawork" / "logs").exists()
    assert p.ensure_log() == tmp_path / ".lingdawork" / "logs" / "lingdawork.log"
    assert (tmp_path / ".lingdawork" / "logs").is_dir()
    assert p.log == tmp_path / ".lingdawork" / "logs" / "lingdawork.log"


def test_user_dir_uses_username(tmp_path: Path):
    p = PathLayout(tmp_path / ".lingdawork")
    assert p.user_dir("alice") == tmp_path / ".lingdawork" / "users" / "alice"


def test_user_dir_rejects_path_segments(tmp_path: Path):
    p = PathLayout(tmp_path / ".lingdawork")
    for bad in ("../etc", "..", "a/b", "a\\b", "foo/../../tmp"):
        try:
            p.user_dir(bad)
        except ValueError:
            continue
        raise AssertionError(bad)


def test_agent_workspace(tmp_path: Path):
    p = PathLayout(tmp_path / ".lingdawork")
    ws = p.agent_workspace("agent01")
    assert ws == tmp_path / ".lingdawork" / "agents" / "agent01"


def test_ensure_root_creates_dir(tmp_path: Path):
    p = PathLayout(tmp_path / ".lingdawork")
    p.ensure_root()
    assert (tmp_path / ".lingdawork").is_dir()


def test_ensure_agent_workspace(tmp_path: Path):
    p = PathLayout(tmp_path / ".lingdawork")
    # New global path
    out = p.ensure_agent_workspace("a1")
    assert out.is_dir()
    assert out == tmp_path / ".lingdawork" / "agents" / "a1"


def test_backups_dir(tmp_path: Path) -> None:
    p = PathLayout(tmp_path / ".lingdawork")
    assert p.backups_dir == tmp_path / ".lingdawork" / "backups"
    assert p.ensure_backups_dir().is_dir()


def test_knowledge_dir(tmp_path: Path) -> None:
    p = PathLayout(tmp_path / ".lingdawork")
    assert p.knowledge_dir == tmp_path / ".lingdawork" / "knowledge"


def test_path_layout_from_env_defaults_to_dot_lingdawork(monkeypatch) -> None:
    monkeypatch.delenv("LINGDAWORK_HOME", raising=False)
    assert PathLayout.from_env().root == Path.home() / ".lingdawork"


def test_path_layout_from_env_honors_lingdawork_home(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("LINGDAWORK_HOME", str(tmp_path))
    assert PathLayout.from_env().root == tmp_path
