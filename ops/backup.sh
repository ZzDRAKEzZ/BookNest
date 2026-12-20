#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
dir=${BACKUP_DIR:-/var/backups/booknest}
install -d -m 700 "$dir"
temp=$(mktemp "$dir/.dump-XXXXXXXX")
trap 'rm -f -- "$temp"' EXIT
dest="$dir/booknest-$(date -u +%Y%m%dT%H%M%S%N).dump"
docker compose exec -T db sh -ec 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc --no-owner --no-acl' > "$temp"
docker compose exec -T db pg_restore --list < "$temp" >/dev/null
mv -- "$temp" "$dest"
# Rotate only completed BookNest archives, always keeping the new archive.
find "$dir" -maxdepth 1 -type f -name 'booknest-*.dump' -mtime +13 ! -name "$(basename "$dest")" -delete
printf '%s\n' "$dest"
