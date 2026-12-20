#!/usr/bin/env bash
# LingDaWork operator smoke check.
#
# Verifies the public health endpoint, the database binding, the installed CLI
# version, data-dir disk headroom and the age of the newest local backup.
# It is safe to run against production: it never writes to the data directory.
#
# Usage:
#   bash scripts/ops_smoke.sh
#   bash scripts/ops_smoke.sh --base-url http://10.0.0.5:8088 --home /data/.lingdawork
#   bash scripts/ops_smoke.sh --max-backup-age-hours 0   # disable backup-age warning
#
# Exit codes: 0 healthy, 1 endpoint/CLI/disk failure, 2 database not bound.
set -euo pipefail

BASE_URL="${LINGDAWORK_HEALTH_URL:-http://127.0.0.1:8088}"
HOME_DIR="${LINGDAWORK_HOME:-${HOME}/.lingdawork}"
MAX_BACKUP_AGE_HOURS=48

while [ "$#" -gt 0 ]; do
  case "$1" in
    --base-url) BASE_URL="$2"; shift 2 ;;
    --home) HOME_DIR="$2"; shift 2 ;;
    --max-backup-age-hours) MAX_BACKUP_AGE_HOURS="$2"; shift 2 ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 1 ;;
  esac
done

BASE_URL="${BASE_URL%/}"
fail() { echo "FAIL  $*" >&2; exit 1; }
warn() { echo "WARN  $*"; }

echo "LingDaWork ops smoke"
echo "  endpoint: ${BASE_URL}"
echo "  home:     ${HOME_DIR}"

HEALTH="$(curl -fsS --max-time 8 "${BASE_URL}/api/health")" \
  || fail "health endpoint unreachable: ${BASE_URL}/api/health"

python3 - "$HEALTH" <<'PY' || exit $?
import json, sys
try:
    data = json.loads(sys.argv[1])
except Exception as exc:
    print(f"FAIL  health response is not JSON: {exc}", file=sys.stderr)
    raise SystemExit(1)
if data.get("ok") is not True:
    print(f"FAIL  health ok != true: {data}", file=sys.stderr)
    raise SystemExit(1)
if data.get("db") is not True:
    print(f"FAIL  database is not bound: {data}", file=sys.stderr)
    raise SystemExit(2)
print(f"OK    health ok=true db=true started_at={data.get('started_at')}")
PY

if command -v lingdawork >/dev/null 2>&1; then
  VERSION="$(lingdawork --version 2>&1 | head -n 1)"
  echo "OK    cli ${VERSION}"
else
  warn "lingdawork CLI not on PATH; skipped version check"
fi

if [ ! -d "$HOME_DIR" ]; then
  warn "data directory does not exist yet: ${HOME_DIR}"
else
  python3 - "$HOME_DIR" "$MAX_BACKUP_AGE_HOURS" <<'PY'
import os, shutil, sys, time
from pathlib import Path

home = Path(sys.argv[1])
max_age = float(sys.argv[2])
usage = shutil.disk_usage(home)
free_gib = usage.free / 1024**3
pct = usage.free / usage.total * 100 if usage.total else 0
level = "OK" if free_gib >= 5 and pct >= 10 else "WARN"
print(f"{level:<5} data disk free={free_gib:.1f} GiB ({pct:.1f}%)")

backups = home / "backups"
archives = sorted(
    (p for p in backups.glob("*.tar.gz") if p.is_file()),
    key=lambda p: p.stat().st_mtime,
    reverse=True,
) if backups.is_dir() else []
if not archives:
    if max_age > 0:
        print(f"WARN  no local backup under {backups}")
else:
    newest = archives[0]
    age_h = (time.time() - newest.stat().st_mtime) / 3600
    level = "WARN" if max_age > 0 and age_h > max_age else "OK"
    print(f"{level:<5} newest backup={newest.name} age={age_h:.1f}h size={newest.stat().st_size/1024**2:.0f} MiB")
PY
fi

echo "PASS  operator smoke complete"
