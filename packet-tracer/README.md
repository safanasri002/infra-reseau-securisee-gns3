# Version Packet Tracer

Version légère de la maquette. pfSense n'existe pas dans Packet Tracer : il est remplacé par un routeur `FW` avec des ACL. Zabbix et l'accès Internet n'y sont pas repris.

## Matériel

| Nœud | Modèle | Remarque |
|------|--------|----------|
| R1, R2, FW | 2811 | éteindre, ajouter le module **NM-2FE2W**, rallumer (donne Fa1/0 et Fa1/1) |
| AGENCE | 2911 | – |
| SW1, SW2 | 2960-24TT | – |
| Switch3, Switch4, Switch5 | 2960-24TT | aucune configuration |
| PC1, PC2, PC3, PC-Admin | PC-PT | – |
| SRV, WebServer | Server-PT | – |

## Câblage

| De | Vers |
|----|------|
| FW Fa0/0 | R1 Fa1/1 |
| FW Fa0/1 | Switch4 → PC-Admin |
| FW Fa1/0 | Switch3 → SRV |
| FW Fa1/1 | Switch5 → WebServer |
| R1 Fa1/0 | R2 Fa0/0 |
| R2 Fa1/0 | AGENCE Gi0/0 |
| AGENCE Gi0/1 | SW1 Gi0/1 |
| SW1 Gi0/2 | SW2 Gi0/2 |
| SW1 Fa0/1 | PC1 |
| SW2 Fa0/1 | PC2 |
| SW2 Fa0/3 | PC3 |

Câble croisé entre deux routeurs et entre deux switchs, câble droit ailleurs.

## Configuration

Répondre `no` à la question de démarrage des routeurs, puis coller les fichiers dans l'onglet CLI.

| Ordre | Fichiers |
|-------|----------|
| 1. Adressage | `configs/02-adressage/` (R1, R2, AGENCE) et `FW-1-interfaces.txt` |
| 2. VLAN | `SW1.txt`, `SW2.txt` et `configs/03-vlan/AGENCE.txt` |
| 3. Routage statique | `configs/04-statique/` |
| 4. OSPF | `configs/05-ospf/`, les fichiers `1-…` puis les `2-…` |
| 5. DHCP | `configs/09-dhcp/AGENCE.txt` et le service DHCP de SRV |
| 6. Filtrage | `configs/08-acl/AGENCE.txt` et `FW-2-filtrage.txt` |

Le filtrage vient en dernier : on valide d'abord que tout communique.

### Postes et serveurs

| Nœud | IP | Passerelle |
|------|----|-----------|
| PC1 | 192.168.5.10/24, puis DHCP | 192.168.5.1 |
| PC2 | 192.168.5.11/24, puis DHCP | 192.168.5.1 |
| PC3 | 192.168.10.100/24 | 192.168.10.1 |
| PC-Admin | 192.168.50.10/24 | 192.168.50.1 |
| SRV | 192.168.20.20/24 | 192.168.20.1 |
| WebServer | 192.168.30.10/24 | 192.168.30.1 |

- **SRV, Services > DHCP :** ajouter un pool `VLAN5`, passerelle 192.168.5.1, début 192.168.5.10, masque 255.255.255.0, puis activer le service.
- **WebServer, Services > HTTP :** activer HTTP et HTTPS.

## Tests

| Test | Attendu |
|------|---------|
| PC1 → ping PC3 | OK |
| `show ip ospf neighbor` sur R2 | 2 voisins FULL |
| PC1, navigateur → http://192.168.30.10 | page affichée |
| PC1 → ping 192.168.30.10 | bloqué (ACL de l'agence) |
| PC1 → ping 192.168.50.10 | bloqué (FW) |
| PC1 → ping 192.168.20.20 | OK |
| SRV → ping PC1 | bloqué (FW) |
| WebServer → ping 192.168.20.20 | bloqué (FW) |
| PC-Admin → ping 10.0.0.2 | OK |

`show access-lists` sur AGENCE et FW montre quelle ligne a bloqué.

## Différence avec pfSense

pfSense suit l'état des connexions. Les ACL ne le font pas : les réponses sont autorisées avec `established` (TCP) et `echo-reply` (ping), ce qui est moins strict.
