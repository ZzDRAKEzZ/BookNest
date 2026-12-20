#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
set -C
domain=${1:?Usage: bash ops/init-env.sh domain}
[[ "$domain" =~ ^[a-z0-9][a-z0-9.-]+\.[a-z0-9]+$ && "$domain" != *..* ]] || exit 2
port=${2:-8111}
[[ "$port" =~ ^[0-9]{4,5}$ ]] && ((port>1023 && port<=65535)) || exit 2
cat > .env <<EOF
POSTGRES_USER=booknest
POSTGRES_DB=booknest
POSTGRES_PASSWORD=$(openssl rand -hex 32)
SECRET_KEY=$(openssl rand -hex 48)
API_PORT=8000
WEB_BIND=127.0.0.1
WEB_PORT=$port
ACCESS_SECONDS=1200
COOKIE_SECURE=true
CORS_ORIGINS=[]
SEED_DEMO=true
DOMAIN=$domain
READER_EMAIL=reader.lab12@example.org
READER_PASSWORD=R7$(openssl rand -hex 16)
STAFF_EMAIL=librarian.lab12@example.org
STAFF_PASSWORD=L8$(openssl rand -hex 16)
EOF
echo "Created a private .env with independent credentials."
