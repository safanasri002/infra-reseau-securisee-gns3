#!/usr/bin/env bash
# Usage : sudo DB_PASSWORD='...' ./install-server.sh   (sans ' ni \ ni / ni & dans le mot de passe)
set -euo pipefail
: "${DB_PASSWORD:?Definir DB_PASSWORD}"
case "$DB_PASSWORD" in *[\'\\/\&]*) echo "Caractere interdit dans DB_PASSWORD" >&2; exit 1;; esac
. /etc/os-release

DEB="$(mktemp --suffix=.deb)"
wget -qO "$DEB" "https://repo.zabbix.com/zabbix/6.0/ubuntu/pool/main/z/zabbix-release/zabbix-release_latest_6.0+ubuntu${VERSION_ID}_all.deb"
dpkg -i "$DEB"
apt-get update
apt-get install -y mysql-server zabbix-server-mysql zabbix-frontend-php zabbix-apache-conf zabbix-sql-scripts zabbix-agent

mysql <<SQL
CREATE DATABASE IF NOT EXISTS zabbix CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
CREATE USER IF NOT EXISTS 'zabbix'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';
GRANT ALL PRIVILEGES ON zabbix.* TO 'zabbix'@'localhost';
SET GLOBAL log_bin_trust_function_creators = 1;
SQL
if [ -z "$(mysql -N -e "SHOW TABLES FROM zabbix LIKE 'users'")" ]; then
  zcat /usr/share/zabbix-sql-scripts/mysql/server.sql.gz | mysql --default-character-set=utf8mb4 zabbix
fi
mysql -e "SET GLOBAL log_bin_trust_function_creators = 0;"

sed -i -E "s/^#? ?DBPassword=.*/DBPassword=${DB_PASSWORD}/" /etc/zabbix/zabbix_server.conf
systemctl enable zabbix-server zabbix-agent apache2
systemctl restart zabbix-server zabbix-agent apache2
echo "Terminer l'assistant sur http://192.168.20.30/zabbix, puis changer le mot de passe Admin."
