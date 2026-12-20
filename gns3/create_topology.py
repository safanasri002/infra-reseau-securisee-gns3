#!/usr/bin/env python3
import base64
import json
import os
import sys
import urllib.request

URL = os.environ.get("GNS3_URL", "http://127.0.0.1:3080") + "/v2"
PROJECT = "infra-reseau-securisee"

NODES = {
    "Cloud1": ("Cloud", -100, -250),
    "pfSense": ("pfSense 2.6.0", -300, 0),
    "R1": ("c7200", -100, 0),
    "R2": ("c7200", 100, 0),
    "AGENCE": ("Cisco IOSv", 300, 0),
    "SW1": ("Cisco IOSvL2", 500, 0),
    "SW2": ("Cisco IOSvL2", 700, 0),
    "Switch3": ("Ethernet switch", -500, 0),
    "Switch4": ("Ethernet switch", -500, -200),
    "Switch5": ("Ethernet switch", -500, 200),
    "PC1": ("VPCS", 500, 200),
    "PC2": ("VPCS", 650, 200),
    "PC3": ("VPCS", 800, 200),
    "PC-Admin": ("VPCS", -700, -200),
    "WindowsServer": ("Windows Server", -750, -60),
    "UbuntuServer": ("Ubuntu 18.04", -750, 40),
    "WebServer": ("Ubuntu 18.04", -700, 200),
    "Cloud2": ("Cloud", -750, 120),
}
CLOUDS = {"Cloud1": "Ethernet", "Cloud2": "VMware Network Adapter VMnet2"}
SLOTS = {"R1": "PA-2FE-TX", "R2": "PA-2FE-TX"}

# (noeud, adaptateur, port, noeud, adaptateur, port)
LINKS = [
    ("pfSense", 0, 0, "R1", 1, 1),
    ("pfSense", 1, 0, "Switch4", 0, 0),
    ("pfSense", 2, 0, "Switch3", 0, 0),
    ("pfSense", 3, 0, "Switch5", 0, 0),
    ("R1", 1, 0, "R2", 0, 0),
    ("R1", 0, 0, "Cloud1", 0, 0),
    ("R2", 1, 0, "AGENCE", 0, 0),
    ("AGENCE", 1, 0, "SW1", 0, 0),
    ("SW1", 2, 0, "SW2", 2, 0),
    ("SW1", 1, 0, "PC1", 0, 0),
    ("SW2", 1, 0, "PC2", 0, 0),
    ("SW2", 3, 0, "PC3", 0, 0),
    ("Switch4", 0, 1, "PC-Admin", 0, 0),
    ("Switch3", 0, 1, "WindowsServer", 0, 0),
    ("Switch3", 0, 2, "UbuntuServer", 0, 0),
    ("Switch3", 0, 3, "Cloud2", 0, 0),
    ("Switch5", 0, 1, "WebServer", 0, 0),
]


def check():
    used = set()
    for a, a_ad, a_po, b, b_ad, b_po in LINKS:
        for end in ((a, a_ad, a_po), (b, b_ad, b_po)):
            assert end[0] in NODES, f"noeud inconnu : {end[0]}"
            assert end not in used, f"port utilise deux fois : {end}"
            used.add(end)
    isolated = set(NODES) - {end[0] for end in used}
    assert not isolated, f"noeuds non cables : {isolated}"


def api(method, path, body=None):
    headers = {"Content-Type": "application/json"}
    if os.environ.get("GNS3_USER"):
        pair = f"{os.environ['GNS3_USER']}:{os.environ.get('GNS3_PASSWORD', '')}"
        headers["Authorization"] = "Basic " + base64.b64encode(pair.encode()).decode()
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(URL + path, data, headers, method=method)
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read()
    return json.loads(raw) if raw else None


def main():
    check()
    if "--check" in sys.argv:
        print(f"OK : {len(NODES)} noeuds, {len(LINKS)} liens")
        return
    templates = {t["name"]: t["template_id"] for t in api("GET", "/templates")}
    missing = {t for t, _, _ in NODES.values()} - set(templates)
    if missing:
        sys.exit("Modeles absents de GNS3 : " + ", ".join(sorted(missing)))
    if any(p["name"] == PROJECT for p in api("GET", "/projects")):
        sys.exit(f"Le projet {PROJECT} existe deja")

    project = "/projects/" + api("POST", "/projects", {"name": PROJECT})["project_id"]
    ids = {}
    for name, (template, x, y) in NODES.items():
        node = api("POST", f"{project}/templates/{templates[template]}", {"x": x, "y": y})
        ids[name] = node["node_id"]
        change = {"name": name}
        if name in SLOTS:
            change["properties"] = {"slot1": SLOTS[name]}
        if name in CLOUDS:
            change["properties"] = {"ports_mapping": [{
                "name": CLOUDS[name], "interface": CLOUDS[name], "type": "ethernet", "port_number": 0}]}
        api("PUT", f"{project}/nodes/{ids[name]}", change)
        print("noeud", name)
    for a, a_ad, a_po, b, b_ad, b_po in LINKS:
        api("POST", f"{project}/links", {"nodes": [
            {"node_id": ids[a], "adapter_number": a_ad, "port_number": a_po},
            {"node_id": ids[b], "adapter_number": b_ad, "port_number": b_po}]})
        print("lien", a, "-", b)


if __name__ == "__main__":
    main()
