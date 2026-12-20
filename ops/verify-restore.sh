#!/usr/bin/env bash
set -euo pipefail
dump=$(realpath "${1:?Pass the dump path}")
test -s "$dump"
cd "$(dirname "$0")/.."
target=restore_verify_$(openssl rand -hex 8)
sql(){ docker compose exec -T db sh -ec 'exec psql -X -U "$POSTGRES_USER" -v ON_ERROR_STOP=1 -d "${1:-$POSTGRES_DB}"' sh "$@"; }
docker compose exec -T db sh -ec 'createdb -U "$POSTGRES_USER" "$1"' sh "$target"
cleanup(){
  docker compose exec -T db sh -ec 'dropdb -U "$POSTGRES_USER" "$1"' sh "$target"
}
trap cleanup EXIT
echo "Restoring into new database $target"
docker compose exec -T db sh -ec 'pg_restore -U "$POSTGRES_USER" --no-owner --no-acl --exit-on-error --single-transaction -d "$1"' sh "$target" < "$dump"
sql "$target" <<'SQL'
SELECT current_database(), version_num FROM alembic_version;
SELECT (SELECT count(*) FROM authors) authors, (SELECT count(*) FROM books) books,
       (SELECT count(*) FROM users) users, (SELECT count(*) FROM loans) loans;
SQL
if [[ "${2:-}" == "--compare" ]]; then
  # Requires an unchanged source since pg_dump. No raw data printed.
  for table in authors books genres book_genres users profiles loans alembic_version; do
    digest(){ echo "COPY (SELECT to_jsonb(t)::text FROM $table t ORDER BY 1) TO STDOUT" | sql "$1" | sha256sum; }
    source_hash=$(digest "")
    restored_hash=$(digest "$target")
    [[ "$source_hash" == "$restored_hash" ]] || { echo "Mismatch: $table"; exit 1; }
    echo "$table: identical rows"
  done
fi
echo "Restore OK. Dropping only the temporary verification database."
