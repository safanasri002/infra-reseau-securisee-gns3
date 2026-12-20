# Étape 01 : Topologie GNS3

## Objectif
Reproduire dans GNS3 la maquette de la figure 3.1 : placer et câbler tous les nœuds, **sans encore rien configurer**.

## Notions à comprendre
- Un câble GNS3 relie **une interface précise** à une autre. Le choix des ports doit correspondre au plan d'adressage (voir [CONTEXT.md](../../CONTEXT.md) §3), sinon les configurations des étapes suivantes ne s'appliqueront pas aux bons ports.
- Sur pfSense, l'ordre des cartes compte : em0 = WAN, em1 = LAN/ADMIN, em2 = OPT1/SERVERS, em3 = OPT2/DMZ.

## Tâches
1. Créer un projet GNS3 `infra-reseau-securisee`.
2. Placer les nœuds :
   - Cloud1, pfSense, R1, R2, Routeur Agence ;
   - Switch1, Switch2 (IOSvL2), Switch3, Switch4, Switch5 (switchs Ethernet simples) ;
   - PC1, PC2, PC3, PC-Admin (VPCS) ;
   - Windows Server, Ubuntu Server, Web Server ;
   - Cloud2 (relié à VMnet2, pour Zabbix).
3. Câbler en suivant ce tableau :

| De | Interface | Vers | Interface |
|----|-----------|------|-----------|
| pfSense | em0 | R1 | Fa1/1 |
| pfSense | em1 | Switch4 | – |
| pfSense | em2 | Switch3 | – |
| pfSense | em3 | Switch5 | – |
| R1 | Fa1/0 | R2 | Fa0/0 |
| R1 | (au choix) | Cloud1 | – |
| R2 | Fa1/0 | Routeur Agence | Gi0/0 |
| Routeur Agence | Gi0/1 | Switch1 | Gi0/0 (trunk) |
| Switch1 | Gi0/2 | Switch2 | Gi0/2 (trunk) |
| Switch1 | Gi0/1 | PC1 | – |
| Switch2 | (accès) | PC2, PC3 | – |
| Switch4 | – | PC-Admin | – |
| Switch3 | – | Windows Server, Ubuntu Server, Cloud2 | – |
| Switch5 | – | Web Server | – |

4. Renommer les nœuds et ajouter des étiquettes (réseau / zone) pour rendre le schéma lisible.

## Vérification
- [ ] *Show interface labels* : chaque lien affiche les bons ports.
- [ ] La topologie correspond à la figure 3.1 et au diagramme de déploiement (figure 2.2).

## Livrables
- `captures/fig-3.1-maquette-gns3.png`

## Journal
_(…)_
