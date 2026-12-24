#!/usr/bin/env bash
# [PROTO] Lab 08 backup of the Northwind lab platform (fictional). Run from LabKit/.
# Backs up: tracehub DB, retrieval index, gateway usage log, Open WebUI volume, Caddy volume,
# deploy config (NOT .env: secrets are inventoried in the runbook, not copied around).
# Restore test: see lab-08 step 7. Record the date of the last successful restore in the runbook.
set -euo pipefail

TARGET="${NW_BACKUP_DIR:-/var/backups/northwind}"
STAMP="$(date +%Y-%m-%d_%H%M)"
DEST="$TARGET/$STAMP"
mkdir -p "$DEST"

# 1. SQLite: use the online backup API so a running service does not give a torn copy.
python3 - "$DEST" <<'EOF'
import sqlite3, sys
src = sqlite3.connect("data/northwind.db")
dst = sqlite3.connect(f"{sys.argv[1]}/northwind.db")
src.backup(dst)
dst.close(); src.close()
EOF

# 2. Index, usage log, config (small files, plain copy).
[ -d index ] && tar -czf "$DEST/index.tgz" index
[ -f data/usage.jsonl ] && cp data/usage.jsonl "$DEST/"
tar -czf "$DEST/deploy-config.tgz" --exclude='*.env' --exclude='.env' deploy services/gateway/aliases.yaml

# 3. Docker volumes (throwaway container that tars the volume).
for vol in northwind_open-webui northwind_caddy_data; do
  if docker volume inspect "$vol" >/dev/null 2>&1; then
    docker run --rm -v "$vol":/v:ro -v "$DEST":/b alpine:3 tar -czf "/b/$vol.tgz" -C /v .
  fi
done

# 4. Checksums so a restore can prove integrity.
( cd "$DEST" && sha256sum * > SHA256SUMS )

# 5. Retention: keep 14 days. Note -mindepth 1 -maxdepth 1: never touch anything but dated folders.
find "$TARGET" -mindepth 1 -maxdepth 1 -type d -name '20*' -mtime +14 -exec rm -rf {} +

echo "backup written to $DEST"
