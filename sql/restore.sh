#!/usr/bin/env sh
set -eu
if [ -z "${1:-}" ]; then echo "Використання: sh sql/restore.sh backups/file.dump"; exit 1; fi
: "${POSTGRES_DB:=ngo_db}"
: "${POSTGRES_USER:=ngo_user}"
cat "$1" | docker compose exec -T db pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists
