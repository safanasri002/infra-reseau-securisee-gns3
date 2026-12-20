# Étape 04 : Routage statique initial

## Objectif
Obtenir une première connectivité de bout en bout avec des **routes statiques**. Cette étape est **temporaire** : elle valide l'adressage avant de passer à OSPF.

## Notions à comprendre
- Un routeur ne connaît que ses réseaux **directement connectés**. Pour tout autre réseau, il lui faut une route statique ou dynamique.
- Syntaxe Cisco : `ip route <réseau> <masque> <next-hop>`.
- **Le routage doit fonctionner dans les deux sens** : si l'aller marche mais que le routeur d'en face n'a pas de route de retour, le ping échoue.

## Tâches
Dresser d'abord, pour chaque routeur, la liste des réseaux qu'il ne connaît pas et indiquer le next-hop pour chacun.

| Routeur | Réseaux à ajouter | Next-hop |
|---------|-------------------|----------|
| R1 | 192.168.5.0/24, 192.168.10.0/24, 192.168.100.0/30 | 10.0.0.6 |
| R1 | 192.168.20.0/24, 192.168.30.0/24, 192.168.50.0/24 | 10.0.0.1 |
| R2 | 192.168.5.0/24, 192.168.10.0/24 | 192.168.100.2 |
| R2 | 10.0.0.0/30, et les réseaux derrière pfSense | 10.0.0.5 |
| Agence | 10.0.0.0/30, 10.0.0.4/30, réseaux derrière pfSense | 192.168.100.1 (ou une route par défaut) |

Sauvegarder sur chaque routeur.

## Vérification
- [ ] `show ip route` : les routes `S` sont présentes.
- [ ] PC1 → ping 10.0.0.5 (R1) : succès.
- [ ] Le ping vers les réseaux derrière pfSense ne fonctionnera qu'après l'étape 07, c'est normal.

## Livrables
- Aucune figure dédiée. Les routes `S` apparaîtront dans les captures de l'étape 05, au moment de leur suppression.

## Journal
_(…)_
