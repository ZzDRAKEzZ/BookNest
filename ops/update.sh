#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
test "$(git branch --show-current)" = lab-12/deploy
git diff --quiet && git diff --cached --quiet || { echo 'Commit local changes first'; exit 1; }
echo "Previous release: $(git rev-parse --short HEAD)"
bash ops/backup.sh
git pull --ff-only
chmod a+r db/seed.sql
docker compose config -q
docker compose up -d --build --wait --wait-timeout 180
docker compose exec -T api alembic current
docker compose ps
port=$(sed -n 's/^WEB_PORT=//p' .env)
curl -fsS "http://127.0.0.1:$port/health"
echo
echo "Current release: $(git rev-parse --short HEAD)"
