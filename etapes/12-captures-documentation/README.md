# Étape 12 : Captures et documentation

## Objectif
S'assurer que la documentation décrit **exactement** la maquette réalisée et que chaque figure correspond à une capture réelle.

## Liste des captures à produire

| Figure | Contenu | Étape |
|--------|---------|-------|
| 3.1 | Maquette GNS3 complète | 01 |
| 3.2 | Configuration des interfaces de R1 | 02 |
| 3.3 | `show ip interface brief` de R2 | 02 |
| 3.4 | Configuration des interfaces du Routeur Agence | 02/03 |
| 3.5 | Configuration VLAN + trunk | 03 |
| 3.6 | `show vlan brief` + `show interfaces trunk` | 03 |
| 3.7 à 3.9 | OSPF sur R1, R2 et le Routeur Agence | 05 |
| 3.10 à 3.12 | Suppression des routes statiques | 05 |
| 3.13 | `show ip ospf neighbor` + passive-interface | 05 |
| 3.14, 3.15 | `ifconfig em0` à `em3` sur pfSense | 06 |
| 3.16 à 3.19 | Règles pfSense (WAN, SERVERS, DMZ) | 07 |
| 3.20 | ACL + application sur les interfaces | 08 |
| 3.21 | Tests ACL | 08/11 |
| 3.22 | Console DHCP Windows | 09 |
| 3.23 | Web Server DMZ | 09 |
| 3.24 | Ajout d'un hôte Zabbix | 10 |
| 3.25 | Hôtes supervisés (disponibles) | 10 |

## Tâches
1. Ranger toutes les captures dans `captures/` selon la convention de nommage.
2. Exporter les configurations finales dans `configs/` (`show running-config` de chaque équipement Cisco, `config.xml` de pfSense).
3. Relire la documentation et corriger les écarts.

## Journal
_(…)_
