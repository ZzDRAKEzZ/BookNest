# BookNest · развёртывание и эксплуатация

## Где проверено

[Временная карточка книги](https://hobby-villa-syndication-deadline.trycloudflare.com/books/42) → Cloudflare Quick Tunnel → Nginx web → FastAPI → PostgreSQL. Контейнеры запущены в WSL. После остановки туннеля URL теряется. TLS и HTTP 301 обслуживает Cloudflare. Через интернет проверены каталог, поиск, прямая ссылка, перезагрузка, /health и сертификат. Авторизованные действия проверены на том же web через loopback. Замеры и журналы находятся в [lab12](lab12/). Время в журналах зависит от часов среды.

Ниже описан перенос на выделенный VPS Ubuntu 24.04. Настройка SSH, DNS, UFW и выпуск сертификата Certbot на VPS ещё не проверены. Для постоянной установки туннель не нужен.

## Подготовка

На машине администратора создайте отдельный ключ с парольной фразой, если ключа ещё нет. Передайте провайдеру только файл .pub. Создайте пользователя deploy с sudo и этим ключом. Сверьте отпечаток сервера через консоль провайдера. В DNS создайте запись A для домена на IPv4 сервера. Публикуйте AAAA только при работающем IPv6. В сетевых правилах провайдера разрешите входящие TCP 22, 80, 443.

```sh
ssh-keygen -t ed25519 -f ~/.ssh/booknest_deploy
ssh -i ~/.ssh/booknest_deploy deploy@SERVER_IP
```

Оставьте исходный сеанс открытым. Проверьте вход по ключу и sudo во втором окне. На чистом сервере со стандартным портом SSH выполните команды ниже. Если применяются другие правила доступа, сначала проверьте их с администратором.

```sh
sudo apt update && sudo apt upgrade -y
sudo apt install -y docker.io docker-compose-v2 docker-buildx nginx certbot ufw git curl openssl
sudo systemctl enable --now docker nginx
printf 'PermitRootLogin no\nPasswordAuthentication no\nKbdInteractiveAuthentication no\nPubkeyAuthentication yes\n' | sudo tee /etc/ssh/sshd_config.d/00-booknest.conf
sudo sshd -t && sudo systemctl reload ssh
sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication|pubkeyauthentication'
sudo ufw default deny incoming
sudo ufw default allow outgoing
for port in 22 80 443; do sudo ufw allow "$port/tcp"; done
sudo ufw enable
sudo ufw status verbose
sudo ss -lntp
```

Проверьте новый сеанс ещё раз. Если вход не работает, через первоначальный сеанс переместите созданный файл за пределы sshd_config.d и повторите проверку и reload. Убедитесь, что нет лишних разрешений IPv4/IPv6. Docker публикует только web на 127.0.0.1. Не открывайте БД и API.

## Первичный запуск

Выполняйте команды в доверенном административном сеансе. Проверьте код ветки перед запуском с правами root. Подставьте свой домен и почту для уведомлений. Сверьте результат getent с адресом VPS.

```sh
sudo -i
git clone -b lab-12/deploy https://github.com/ZzDRAKEzZ/BookNest.git /srv/booknest
cd /srv/booknest
read -rp 'Domain: ' DOMAIN
read -rp 'ACME email: ' EMAIL
getent ahosts "$DOMAIN"
bash ops/init-env.sh "$DOMAIN" 8122
stat -c '%a %n' .env
git check-ignore .env
docker compose config -q
docker compose up -d --build --wait
docker compose ps
docker compose logs --tail=40 api
docker compose exec -T api alembic current
bash ops/demo.sh
bash ops/enable-tls.sh "$EMAIL"
systemctl list-timers certbot.timer
curl -I "http://$DOMAIN/books/42"
curl -fsS "https://$DOMAIN/health"
```

Скрипт init-env создаёт .env один раз с закрытыми правами. POSTGRES_USER, POSTGRES_DB и POSTGRES_PASSWORD задают доступ к PostgreSQL. SECRET_KEY генерируется заново для этой установки. API_PORT задаёт внутренний порт. WEB_BIND=127.0.0.1 и WEB_PORT задают адрес для внешнего Nginx. DOMAIN используется в конфигурации TLS. ACCESS_SECONDS задаёт срок токена. COOKIE_SECURE=true требует HTTPS. CORS_ORIGINS=[] подходит для одного источника. SEED_DEMO=true включает учебные данные. READER_EMAIL, READER_PASSWORD, STAFF_EMAIL и STAFF_PASSWORD используются для двух демонстрационных ролей. Передавайте доступы проверяющему лично, затем смените их. Не выводите полный docker compose config в общий журнал.

enable-tls запускает проверку ACME через webroot, настраивает редирект, проверяет nginx -t, таймер и certbot renew --dry-run. Для диагностики используйте certbot certificates и journalctl -u certbot. Проверьте в браузере срок и имя сертификата. С телефона откройте /books/42 и обновите страницу. Зарегистрируйте читателя, выйдите, создайте книгу под библиотекарем, найдите её под читателем, возьмите и верните. Проверьте сохранение после обновления.

## Обновление

В /srv/booknest выполните `bash ops/update.sh`. Скрипт сохраняет дамп, выполняет git pull --ff-only, пересборку, ожидание готовности и проверку ревизии Alembic и /health. Миграции запускаются при старте api. Сравните SHA и интерфейс до и после, повторите внешнюю проверку. При сбое сохраните логи и остановите запись. Проверьте совместимость схемы перед возвратом к предыдущей версии через git revert в исходной ветке. Не удаляйте том.

## Копирование и восстановление

```sh
cd /srv/booknest
install -m 644 ops/booknest-backup.{service,timer} /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now booknest-backup.timer
systemctl list-timers booknest-backup.timer
dump=$(bash ops/backup.sh)
bash ops/verify-restore.sh "$dump" --compare
```

Таймер рассчитан на 03:15 UTC. В /var/backups/booknest хранятся архивы за 14 дней. Для другой директории задайте BACKUP_DIR. Храните дополнительную зашифрованную копию вне VPS. Проверка создаёт одноразовую БД, восстанавливает pg_restore в транзакции и удаляет только эту БД. Сравнение восьми таблиц требует отсутствия записей после дампа. Для старого архива опустите --compare.

Для аварийного восстановления сначала проверьте архив, сохраните текущую БД и остановите запись. В том же сеансе с выбранным dump восстановите данные в новую постоянную БД.

```sh
docker compose stop api
target=booknest_recovery_$(date +%s)
docker compose exec -T db sh -ec 'createdb -U "$POSTGRES_USER" "$1"' sh "$target" &&
docker compose exec -T db sh -ec 'pg_restore -U "$POSTGRES_USER" -d "$1" --no-owner --no-acl --single-transaction --exit-on-error' sh "$target" < "$dump"
echo "$target"
```

Только после успешного восстановления укажите выведенное имя в POSTGRES_DB в .env, отключите SEED_DEMO и выполните docker compose up -d --wait. Проверьте ревизию, выдачи и вход. Для возврата восстановите прежние значения .env и повторите запуск. Старую базу сохраните.

## Если сайт недоступен

В /srv/booknest первыми выполните три команды.

```sh
docker compose ps
docker compose logs --tail=80 web api db
curl -i --max-time 5 http://127.0.0.1:$(sed -n 's/^WEB_PORT=//p' .env)/health
```

Если локально 200, проверьте DNS, ufw status, nginx -t, systemctl status nginx и сертификат. Для 502 сравните WEB_PORT с proxy_pass. При сбое api проверьте alembic current, pg_isready внутри db и df -h. Для ошибки запроса ищите request_id в логах api. После исправления проверьте публичный /health и карточку книги.

[SSH](https://documentation.ubuntu.com/server/how-to/security/openssh-server/) · [UFW](https://documentation.ubuntu.com/server/how-to/security/firewalls/) · [Certbot](https://eff-certbot.readthedocs.io/en/stable/using.html) · [Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)
