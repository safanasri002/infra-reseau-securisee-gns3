# Étape 02 : Adressage des routeurs

## Objectif
Configurer les interfaces de R1, R2 et du Routeur Agence (sauf les sous-interfaces des VLAN, traitées à l'étape 03) et valider chaque lien point à point.

## Notions à comprendre
- **/30 (255.255.255.252)** : 4 adresses, dont 2 utilisables. C'est la taille idéale pour un lien entre deux routeurs.
- **`no shutdown`** : les interfaces Cisco sont éteintes par défaut.
- **`description`** : elle ne change rien au fonctionnement, mais elle rend le dépannage et les captures lisibles.
- Mode CLI Cisco : `enable` → `configure terminal` → `interface …` → `exit` → `write memory`.

## Tâches
| Routeur | Interface | IP | Description |
|---------|-----------|----|-------------|
| R1 | Fa1/1 | 10.0.0.2/30 | Vers_pfSense_em0 |
| R1 | Fa1/0 | 10.0.0.5/30 | Vers_R2 |
| R2 | Fa0/0 | 10.0.0.6/30 | Vers_R1 |
| R2 | Fa1/0 | 192.168.100.1/30 | Vers_Agence |
| Agence | Gi0/0 | 192.168.100.2/30 | Vers_R2 |

1. Donner un nom d'hôte à chaque routeur.
2. Configurer les adresses et les descriptions, puis activer les interfaces.
3. Sauvegarder.

## Vérification
- [ ] `show ip interface brief` : les interfaces configurées sont **up/up**.
- [ ] Ping R1 → 10.0.0.6, R2 → 192.168.100.2 : succès.
- [ ] Ping R1 → 10.0.0.1 : il échouera tant que pfSense n'est pas configuré (étape 06), c'est normal.

## Pièges fréquents
- Une erreur de masque (/24 au lieu de /30) passe inaperçue au ping local, mais casse le routage plus tard.
- Si vous oubliez `write memory`, la configuration est perdue au redémarrage du nœud.

## Livrables
- `fig-3.2` (R1), `fig-3.3` (R2 : `show ip interface brief`), `fig-3.4` (Agence).
- Tableaux 3.4, 3.5 et 3.6.

## Journal
_(…)_
