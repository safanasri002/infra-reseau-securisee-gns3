# Étape 07 : pfSense, routes statiques et règles de filtrage

## Objectif
1. Indiquer à pfSense comment atteindre les réseaux de l'agence (routes statiques).
2. Traduire la matrice des flux ([CONTEXT.md](../../CONTEXT.md) §5) en règles pfSense, interface par interface.

## Notions à comprendre
- **Gateway et route statique** : *System > Routing > Gateways* déclare 10.0.0.2 (R1), puis *Static Routes* indique que 192.168.5.0/24, 192.168.10.0/24 et 192.168.100.0/30 passent par cette passerelle.
- **Une règle s'évalue à l'entrée de l'interface** où le paquet arrive. Exemple : PC1 → serveur Windows arrive par le **WAN**, donc la règle se place dans l'onglet WAN.
- **First match wins** : les règles sont lues de haut en bas. Placez les blocages précis au-dessus des autorisations plus larges.
- **Deny implicite** : sur une interface sans règle, tout est bloqué (sauf le LAN, qui a une règle « allow all » par défaut).
- **Stateful** : les réponses aux connexions autorisées passent automatiquement.
- **Alias** (facultatif) : regrouper par exemple `VLAN_USERS = 192.168.5.0/24, 192.168.10.0/24` rend les règles plus courtes et plus lisibles.

## Tâches

### 1. Routage et NAT
- Créer la gateway `R1_GW` (10.0.0.2) sur le WAN.
- Ajouter les routes statiques vers 5.0/24, 10.0/24 et 100.0/30 via R1_GW.
- *Firewall > NAT > Outbound* : vérifier que le trafic interne n'est pas traduit par NAT (passer en *Hybrid* ou *Manual* si besoin).

### 2. Règles WAN (trafic venant des VLAN et des routeurs)
| # | Action | Proto | Source | Destination | Port | But |
|---|--------|-------|--------|-------------|------|-----|
| 1 | Block | any | VLAN 5 / VLAN 10 | 192.168.50.0/24 | * | isoler ADMIN |
| 2 | Block | TCP | VLAN 5 / VLAN 10 | 192.168.20.20 | 3389 | pas de RDP |
| 3 | Block | TCP | VLAN 5 / VLAN 10 | 192.168.20.20 | 22 | pas de SSH |
| 4 | Pass | TCP/UDP | VLAN 5 / VLAN 10 | 192.168.20.20 | 53 | DNS |
| 5 | Pass | TCP | VLAN 5 / VLAN 10 | 192.168.20.20 | 443 | HTTPS |
| 6 | Pass | UDP | 192.168.5.1 / 192.168.10.1 | 192.168.20.20 | 67 | relais DHCP |
| 7 | Pass | ICMP | VLAN 5 / VLAN 10 | 192.168.20.20 | – | diagnostic |
| 8 | Pass | TCP | VLAN 5 / VLAN 10 | 192.168.30.10 | 80, 443 | Web DMZ |
| 9 | Pass | ICMP | 10.0.0.0/30, 10.0.0.4/30 | 10.0.0.1, DMZ | – | tests depuis les routeurs |
| 10 | Pass | ICMP | VLAN 5 / VLAN 10 | 10.0.0.1 | – | test C5 |

### 3. Règles SERVERS (OPT1)
| Action | Source | Destination | But |
|--------|--------|-------------|-----|
| Block | 192.168.20.0/24 | VLAN 5 | les serveurs n'initient pas vers les utilisateurs |
| Block | 192.168.20.0/24 | VLAN 10 | idem |
| Pass | Zabbix 192.168.20.30 | any, ports 53/80/443 | mises à jour (gateway CLOUDADMIN_GW si utilisée) |
| Pass | Zabbix 192.168.20.30 | hôtes supervisés, port 10050 | supervision (voir étape 10) |
| Pass | ICMP depuis 20.0/24 | any | diagnostic |

### 4. Règles DMZ (OPT2)
| Action | Source | Destination | Port |
|--------|--------|-------------|------|
| Block | 192.168.30.0/24 | réseaux internes (20, 50, 5, 10) | * |
| Pass | 192.168.30.0/24 | any | ICMP, 53, 80 |

Le blocage vers les réseaux internes doit venir **en premier**, sinon la règle « any » laisse la DMZ joindre le réseau interne.

### 5. LAN (ADMIN)
- Conserver la règle « allow all », ou la restreindre à SSH, HTTPS et ICMP vers les équipements.

## Vérification
- [ ] PC1 → ping 192.168.20.20 : succès. PC1 → ping 192.168.50.10 : échec.
- [ ] *Status > System Logs > Firewall* : les blocages attendus apparaissent.
- [ ] Depuis le Web Server : ping 192.168.20.20 échoue (DMZ vers interne bloqué).
- [ ] PC-Admin → SSH ou ping vers R1 : succès.

## Pièges fréquents
- Une règle placée dans le mauvais onglet ne fonctionne pas. Rappel : la règle va sur l'interface où le trafic **entre**.
- « Block private networks » encore coché sur le WAN : rien ne passe.
- *Easy Rule* (créée depuis les logs) est pratique, mais elle produit des règles sans description. Renommez-les.

## Livrables
- `fig-3.16` (autorisations vers 192.168.20.20), `fig-3.17` (blocages ADMIN / RDP / SSH), `fig-3.18` (SERVERS), `fig-3.19` (DMZ).
- `configs/pfsense-etape07.xml`

## Journal
_(…)_
