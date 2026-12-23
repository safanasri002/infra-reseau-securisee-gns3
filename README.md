# Infrastructure réseau sécurisée : maquette GNS3

Projet personnel, réalisé pour une **société fictive** dont le siège est relié à une agence : concevoir, monter et valider dans **GNS3** une infrastructure réseau segmentée et sécurisée, avec :

- des VLAN utilisateurs (5 et 10) et du routage inter-VLAN ;
- du routage dynamique **OSPF** entre trois routeurs Cisco ;
- un pare-feu **pfSense** qui sépare les zones WAN, ADMIN, SERVERS et DMZ ;
- des **ACL** sur le routeur de l'agence ;
- un serveur Web isolé en **DMZ** ;
- la supervision avec **Zabbix**.

![Topologie de la maquette](captures/schema-topologie.svg)

> Le fichier [CONTEXT.md](CONTEXT.md) est la **source de vérité technique** (topologie, adressage, matrice des flux, décisions). Consultez-le avant chaque étape.

## Organisation du dépôt

```
reseau/
├── README.md            ← ce fichier (vue d'ensemble + feuille de route)
├── CONTEXT.md           ← référence technique du projet
├── etapes/              ← un dossier par étape, chacun avec son README
├── gns3/                ← création de la topologie par l'API GNS3
├── configs/             ← configurations Cisco et VPCS par étape, script pfSense
├── packet-tracer/       ← version légère pour Cisco Packet Tracer
├── serveurs/            ← Windows Server (DHCP), Ubuntu Server, Web DMZ
├── zabbix/              ← installation du serveur et des agents, création des hôtes
├── tests/               ← vérification du routage et tests VPCS
└── captures/            ← (plus tard) captures d'écran
```

## État du code

Le code n'a **pas encore été exécuté sur la maquette**. Seuls la syntaxe des scripts (sauf le PHP de pfSense), le câblage et la cohérence du routage ont été vérifiés, avec ces commandes, qui ne demandent pas GNS3 :

```
python gns3/create_topology.py --check
python tests/check_routing.py configs
```

Les mots de passe se passent par variables d'environnement. Les images Cisco, Windows et pfSense ne sont pas fournies.

## Feuille de route

Suivez les étapes **dans l'ordre**. Chacune dépend de la précédente et se termine par une vérification. Ne passez pas à la suivante tant que la vérification échoue.

| # | Étape | Résultat attendu | Captures |
|---|-------|------------------|--------------------|
| 00 | [Préparation de l'environnement](etapes/00-preparation-environnement/README.md) | GNS3, GNS3 VM et toutes les images fonctionnent | – |
| 01 | [Topologie GNS3](etapes/01-topologie-gns3/README.md) | Tous les nœuds sont placés et câblés | 3.1 |
| 02 | [Adressage des routeurs](etapes/02-adressage-routeurs/README.md) | Les liens /30 répondent au ping | 3.2, 3.3, 3.4 |
| 03 | [VLAN et trunk](etapes/03-vlan-trunk/README.md) | Les PC des VLAN joignent leur passerelle | 3.5, 3.6 |
| 04 | [Routage statique initial](etapes/04-routage-statique/README.md) | Connectivité de bout en bout (temporaire) | – |
| 05 | [OSPF](etapes/05-ospf/README.md) | Voisins à l'état FULL, routes statiques redondantes supprimées | 3.7 à 3.13 |
| 06 | [pfSense : installation et interfaces](etapes/06-pfsense-interfaces/README.md) | Les 4 interfaces sont up, la WebGUI est accessible | 3.14, 3.15 |
| 07 | [pfSense : routes et règles](etapes/07-pfsense-regles/README.md) | La matrice des flux est appliquée | 3.16 à 3.19 |
| 08 | [ACL du routeur de l'agence](etapes/08-acl/README.md) | VLAN → DMZ limité à HTTP/HTTPS | 3.20, 3.21 |
| 09 | [Serveurs](etapes/09-serveurs/README.md) | DHCP, Ubuntu Server et Web DMZ opérationnels | 3.22, 3.23 |
| 10 | [Supervision Zabbix](etapes/10-zabbix/README.md) | Les hôtes sont supervisés et leur disponibilité est visible | 3.24, 3.25 |
| 11 | [Tests et validation](etapes/11-tests-validation/README.md) | Tous les scénarios sont conformes | Tableau 3.8 |
| 12 | [Captures et documentation](etapes/12-captures-documentation/README.md) | Documentation cohérente avec la maquette | toutes |

## Méthode de travail

1. Lire le README de l'étape (objectif, notions, tâches).
2. Réaliser les tâches dans GNS3.
3. Lancer les vérifications listées.
4. Sauvegarder (`write memory` sur les équipements Cisco, export de la configuration pfSense, snapshot du projet GNS3).
5. Prendre les captures prévues et les ranger dans `captures/`.
6. Noter les écarts et les problèmes rencontrés dans la section « Journal » du README de l'étape.

## État d'avancement

- [ ] 00 Préparation
- [ ] 01 Topologie
- [ ] 02 Adressage
- [ ] 03 VLAN
- [ ] 04 Routage statique
- [ ] 05 OSPF
- [ ] 06 pfSense interfaces
- [ ] 07 pfSense règles
- [ ] 08 ACL
- [ ] 09 Serveurs
- [ ] 10 Zabbix
- [ ] 11 Tests
- [ ] 12 Documentation
