#!/usr/bin/env sh
set -eu
: "${POSTGRES_DB:=ngo_db}"
: "${POSTGRES_USER:=ngo_user}"
mkdir -p backups
docker compose exec -T db pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc > "backups/ngo_$(date +%Y%m%d_%H%M%S).dump"
echo "Резервну копію створено в каталозі backups/"
