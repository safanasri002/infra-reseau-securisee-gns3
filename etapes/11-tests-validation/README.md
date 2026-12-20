# Étape 11 : Tests et validation

## Objectif
Prouver, scénario par scénario, que la maquette respecte la matrice des flux ([CONTEXT.md](../../CONTEXT.md) §5). Chaque test indique un résultat **attendu** et un résultat **obtenu**.

## Notions à comprendre
- Un test « bloqué » n'a de valeur que si l'on sait **qui** bloque : l'ACL (compteurs dans `show access-lists`) ou pfSense (*Firewall Logs*). Vérifiez donc les deux.
- Un test négatif (bloqué) se valide toujours avec un test positif sur le même chemin, sinon on ne sait pas si le blocage vient du filtrage ou d'une panne de routage.

## Grille de tests

### Connectivité et routage
| # | Test | Attendu | Obtenu |
|---|------|---------|--------|
| C1 | `show ip ospf neighbor` sur les 3 routeurs | FULL | |
| C2 | `show ip route` sur l'Agence : routes O vers 10.0.0.x et O E2 vers 20/30/50 | présentes | |
| C3 | PC1 → 192.168.5.1 | OK | |
| C4 | PC1 → PC3 (inter-VLAN) | OK | |
| C5 | PC1 → 10.0.0.1 | OK | |
| C6 | PC1 obtient son IP par DHCP | OK | |

### Filtrage (tableau 3.8 enrichi)
| # | Source | Destination | Service | Attendu | Bloqué par | Obtenu |
|---|--------|-------------|---------|---------|------------|--------|
| F1 | PC1 (VLAN 5) | 192.168.30.10 | HTTP 80 | Autorisé | – | |
| F2 | PC1 (VLAN 5) | 192.168.30.10 | ICMP | Bloqué | ACL | |
| F3 | PC3 (VLAN 10) | 192.168.30.10 | HTTPS 443 | Autorisé | – | |
| F4 | PC3 (VLAN 10) | 192.168.30.10 | ICMP | Bloqué | ACL | |
| F5 | PC1 (VLAN 5) | 192.168.50.10 | ICMP | Bloqué | pfSense | |
| F6 | PC1 | 192.168.20.20 | ICMP / DNS | Autorisé | – | |
| F7 | PC1 | 192.168.20.20 | RDP 3389 / SSH 22 | Bloqué | pfSense | |
| F8 | Windows Server | PC1 | ICMP (initié) | Bloqué | pfSense | |
| F9 | Web Server (DMZ) | 192.168.20.20 | ICMP | Bloqué | pfSense | |
| F10 | PC-Admin | R1 / pfSense | ICMP / HTTPS | Autorisé | – | |

### Supervision
| # | Test | Attendu | Obtenu |
|---|------|---------|--------|
| S1 | Tous les hôtes ZBX en vert | OK | |
| S2 | Arrêt du Web Server → alerte | alerte | |
| S3 | Redémarrage → résolution | résolu | |

## Tâches
1. Dérouler chaque test et remplir la colonne « Obtenu ».
2. Pour chaque écart : trouver la cause, corriger, relancer le test et noter la correction dans le journal.
3. Faire une capture pour chaque test représentatif.

## Livrables
- Tableau 3.8 complété (et éventuellement enrichi avec cette grille).
- Captures des tests.

## Journal
_(…)_
