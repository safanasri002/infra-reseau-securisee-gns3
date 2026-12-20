#!/usr/bin/env bash
# Usage : sudo ./setup-web.sh   (acces Internet necessaire pour apt)
set -euo pipefail
cd "$(dirname "$0")"

apt-get update
apt-get install -y nginx openssl
install -m 644 index.html /var/www/html/index.html

if [ ! -f /etc/ssl/private/dmz.key ]; then
  openssl req -x509 -nodes -newkey rsa:2048 -days 365 -subj "/CN=192.168.30.10" \
    -keyout /etc/ssl/private/dmz.key -out /etc/ssl/certs/dmz.crt
  chmod 600 /etc/ssl/private/dmz.key
fi

cat > /etc/nginx/sites-available/default <<'CONF'
server {
    listen 80 default_server;
    listen 443 ssl default_server;
    ssl_certificate     /etc/ssl/certs/dmz.crt;
    ssl_certificate_key /etc/ssl/private/dmz.key;
    server_tokens off;
    root /var/www/html;
    index index.html;
}
CONF
nginx -t
systemctl enable nginx
systemctl restart nginx
curl -fsS http://127.0.0.1 | grep "WebServer DMZ OK"
