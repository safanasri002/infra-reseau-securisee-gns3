#!/usr/bin/env python3
import json
import os
import urllib.request

URL = os.environ.get("ZABBIX_URL", "http://192.168.20.30/zabbix/api_jsonrpc.php")
GROUP = "Maquette"
AGENT, ICMP = "agent", "icmp"
HOSTS = [
    ("SRV", "192.168.20.20", "Windows by Zabbix agent", AGENT),
    ("Ubuntu-Server", "192.168.20.50", "Linux by Zabbix agent", AGENT),
    ("WebServer-DMZ", "192.168.30.10", "Linux by Zabbix agent", AGENT),
    ("R1", "10.0.0.2", "ICMP Ping", ICMP),
    ("R2", "10.0.0.6", "ICMP Ping", ICMP),
    ("AGENCE", "192.168.100.2", "ICMP Ping", ICMP),
]
token = None


def call(method, params):
    body = {"jsonrpc": "2.0", "method": method, "params": params, "id": 1}
    if token:
        body["auth"] = token
    request = urllib.request.Request(
        URL, json.dumps(body).encode(), {"Content-Type": "application/json-rpc"})
    with urllib.request.urlopen(request, timeout=15) as response:
        answer = json.load(response)
    if "error" in answer:
        raise RuntimeError(f"{method}: {answer['error'].get('data')}")
    return answer["result"]


def main():
    global token
    token = call("user.login", {"username": os.environ["ZABBIX_USER"],
                                "password": os.environ["ZABBIX_PASSWORD"]})
    groups = call("hostgroup.get", {"filter": {"name": [GROUP]}})
    group_id = groups[0]["groupid"] if groups else call("hostgroup.create", {"name": GROUP})["groupids"][0]
    for name, ip, template, kind in HOSTS:
        if call("host.get", {"filter": {"host": [name]}}):
            print(f"{name} : existe deja")
            continue
        templates = call("template.get", {"filter": {"host": [template]}})
        if not templates:
            raise RuntimeError(f"Modele introuvable : {template}")
        host = {"host": name, "groups": [{"groupid": group_id}],
                "templates": [{"templateid": templates[0]["templateid"]}],
                "interfaces": [{"type": 1, "main": 1, "useip": 1, "ip": ip, "dns": "", "port": "10050"}]}
        call("host.create", host)
        print(f"{name} : cree ({'agent' if kind == AGENT else 'ping'})")


if __name__ == "__main__":
    main()
