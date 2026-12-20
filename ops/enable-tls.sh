#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
email=${1:?Usage: bash ops/enable-tls.sh ACME_EMAIL}
domain=$(sed -n 's/^DOMAIN=//p' .env)
port=$(sed -n 's/^WEB_PORT=//p' .env)
[[ "$domain" =~ ^[a-z0-9][a-z0-9.-]+\.[a-z0-9]+$ && "$domain" != *..* && "$port" =~ ^[0-9]{4,5}$ ]] || exit 2
grep -qx 'COOKIE_SECURE=true' .env
grep -qx 'WEB_BIND=127.0.0.1' .env
getent ahosts "$domain" >/dev/null
curl -fsS "http://127.0.0.1:$port/health"
site=/etc/nginx/conf.d/booknest.conf
install -d -m 755 /var/www/booknest-acme/.well-known/acme-challenge
if [[ -e "$site" ]] && ! grep -Fq "server_name $domain;" "$site"; then
    echo "Site belongs to another domain. Stop." >&2; exit 1
fi
if [[ ! -f "/etc/letsencrypt/live/$domain/fullchain.pem" ]]; then
    cat > "$site" <<EOF
server {
    listen 80;
    listen [::]:80;
    server_name $domain;
    location ^~ /.well-known/acme-challenge/ { root /var/www/booknest-acme; }
    location / { return 503; }
}
EOF
    nginx -t
    systemctl reload nginx
    certbot certonly --webroot -w /var/www/booknest-acme --cert-name "$domain" -d "$domain" --email "$email" --agree-tos --non-interactive
fi
sed -e "s/__DOMAIN__/$domain/g" -e "s/__PORT__/$port/g" ops/nginx.conf.in > "$site.new"
if [[ -e "$site" ]]; then cp "$site" "$site.previous"; fi
mv "$site.new" "$site"
if ! nginx -t; then
    if [[ -f "$site.previous" ]]; then mv "$site.previous" "$site"; else mv "$site" "$site.failed"; fi
    exit 1
fi
systemctl reload nginx
install -d /etc/letsencrypt/renewal-hooks/deploy
printf '%s\n' '#!/bin/sh' 'nginx -t && systemctl reload nginx' >/etc/letsencrypt/renewal-hooks/deploy/booknest
chmod 755 /etc/letsencrypt/renewal-hooks/deploy/booknest
systemctl enable --now certbot.timer
certbot renew --cert-name "$domain" --dry-run
curl -fsS "https://$domain/health"
