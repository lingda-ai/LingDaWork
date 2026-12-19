#!/usr/bin/env python3
"""Fail when private enterprise code or secrets leak into the public repo.

The public ``LingDaWork`` repository is the MIT community edition. Enterprise
modules live in ``LingDaWork-Enterprise`` and are installed as a separate wheel;
they must never be copied here, not even behind a feature flag.

Usage:
    python scripts/check_open_boundary.py
    python scripts/check_open_boundary.py --root . --json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".venv",
    ".venv-online",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
    "dist",
    "build",
    "dashboard/dist",
    "src/lingdawork/dashboard/assets",
}

SKIP_DIR_NAMES = {
    ".git",
    ".venv",
    ".venv-online",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
    "dist",
    "build",
}

FORBIDDEN_PATHS = (
    "ee",
    "industry",
    "deploy/customers",
    ".github-private",
)

TEXT_SUFFIXES = {
    ".py",
    ".pyi",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".md",
    ".toml",
    ".yml",
    ".yaml",
    ".json",
    ".sql",
    ".sh",
    ".cfg",
    ".ini",
    ".txt",
}

# Substrings that only exist in the private edition. Secret scanning is handled
# by gitleaks/CI, not here: security docs legitimately quote key headers.
FORBIDDEN_MARKERS = (
    "lingdawork_enterprise",
    "from lingdawork_enterprise",
    "import lingdawork_enterprise",
    "ee_schema_version",
)

MAX_BYTES = 1_500_000


@dataclass(frozen=True)
class Violation:
    path: str
    line: int
    marker: str

    def as_dict(self) -> dict[str, object]:
        return {"path": self.path, "line": self.line, "marker": self.marker}


def _iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root).as_posix()
        dirnames[:] = [
            name
            for name in dirnames
            if name not in SKIP_DIR_NAMES and f"{rel_dir}/{name}".lstrip("./") not in SKIP_DIRS
        ]
        for filename in filenames:
            path = Path(dirpath) / filename
            rel = path.relative_to(root).as_posix()
            if any(rel == item or rel.startswith(item + "/") for item in SKIP_DIRS):
                continue
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_BYTES:
                    continue
            except OSError:
                continue
            files.append(path)
    return files


def check(root: Path) -> list[Violation]:
    root = root.resolve()
    violations: list[Violation] = []

    for rel in FORBIDDEN_PATHS:
        candidate = root / rel
        if candidate.exists():
            violations.append(Violation(rel, 0, "forbidden path"))

    for path in _iter_files(root):
        rel = path.relative_to(root).as_posix()
        if rel == "scripts/check_open_boundary.py":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            for marker in FORBIDDEN_MARKERS:
                if marker in line:
                    violations.append(Violation(rel, lineno, marker))
    return violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root (default: cwd)")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args(argv)

    violations = check(Path(args.root))
    if args.json:
        print(json.dumps([v.as_dict() for v in violations], ensure_ascii=False, indent=2))
    elif violations:
        for violation in violations:
            location = (
                violation.path if not violation.line else f"{violation.path}:{violation.line}"
            )
            print(f"{location}: {violation.marker}", file=sys.stderr)
        print(
            f"\n{len(violations)} open-boundary violation(s). "
            "Move private code to LingDaWork-Enterprise.",
            file=sys.stderr,
        )
    else:
        print("open boundary OK: no private edition markers found")
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
