#!/usr/bin/env bash
# Usage : sudo ./install-agent.sh Ubuntu-Server   (ou WebServer-DMZ)
set -euo pipefail
NAME="${1:?Usage: $0 <nom-de-l-hote-dans-Zabbix>}"
SERVER=192.168.20.30
. /etc/os-release

DEB="$(mktemp --suffix=.deb)"
wget -qO "$DEB" "https://repo.zabbix.com/zabbix/6.0/ubuntu/pool/main/z/zabbix-release/zabbix-release_latest_6.0+ubuntu${VERSION_ID}_all.deb"
dpkg -i "$DEB"
apt-get update
apt-get install -y zabbix-agent

sed -i -E "s/^Server=.*/Server=${SERVER}/; s/^ServerActive=.*/# ServerActive=/; s/^Hostname=.*/Hostname=${NAME}/" /etc/zabbix/zabbix_agentd.conf
if ufw status | grep -q "Status: active"; then
  ufw allow from "$SERVER" to any port 10050 proto tcp
fi
systemctl enable zabbix-agent
systemctl restart zabbix-agent
