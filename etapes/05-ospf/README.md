# Étape 05 : OSPF et suppression des routes statiques

## Objectif
Remplacer les routes statiques entre R1, R2 et le Routeur Agence par du routage dynamique **OSPF (area 0)**, tout en conservant l'accès aux réseaux situés derrière pfSense.

## Notions à comprendre
- **OSPF** : un protocole à état de liens. Les routeurs deviennent voisins (Hello), échangent leurs LSA et calculent les meilleurs chemins (algorithme SPF de Dijkstra).
- **`network <réseau> <wildcard> area 0`** : active OSPF sur les interfaces dont l'adresse correspond. La wildcard est l'inverse du masque (/30 → 0.0.0.3, /24 → 0.0.0.255).
- **Router-ID** : l'identifiant unique de chaque routeur (1.1.1.1, 2.2.2.2, 3.3.3.3).
- **États des voisins** : DOWN → INIT → 2-WAY → EXSTART → EXCHANGE → LOADING → **FULL**. On vise FULL.
- **DR/BDR** : élus sur les segments Ethernet. Sur un lien /30, cela n'a pas d'importance.
- **passive-interface** : le réseau est annoncé, mais aucun Hello n'est envoyé sur l'interface. On l'utilise vers les VLAN des PC, à la fois pour la sécurité et pour éviter du trafic inutile.
- **Distance administrative** : statique = 1, OSPF = 110. Tant qu'une route statique existe, elle **masque** la route OSPF. C'est pour cela qu'on supprime les routes statiques redondantes.
- **Redistribution** : pfSense ne parle pas OSPF. R1 doit donc injecter ses routes statiques vers 20/30/50 dans OSPF, ou annoncer une route par défaut, pour que R2 et le Routeur Agence les apprennent.

## Tâches
1. **R1** : processus OSPF 1, router-id 1.1.1.1, annoncer 10.0.0.0/30 (Fa1/1 en passive-interface) et 10.0.0.4/30. Garder les routes statiques vers 192.168.20/30/50.0 via 10.0.0.1 et les **redistribuer** dans OSPF.
2. **R2** : router-id 2.2.2.2, annoncer 10.0.0.4/30 et 192.168.100.0/30.
3. **Routeur Agence** : router-id 3.3.3.3, annoncer 192.168.100.0/30, 192.168.5.0/24 et 192.168.10.0/24 ; passive-interface sur Gi0/1.5 et Gi0/1.10.
4. Vérifier que les adjacences montent (message `%OSPF-5-ADJCHG … FULL`).
5. **Supprimer les routes statiques redondantes** avec `no ip route …` :
   - R1 : vers 5.0, 10.0, 100.0 ;
   - R2 : vers 5.0, 10.0, 10.0.0.0/30, et vers 20.0, 30.0, 50.0 (apprises en O E2) ;
   - Agence : vers 10.0.0.0/30, 10.0.0.4/30, et vers 20.0, 30.0, 50.0 (apprises en O E2).
6. Sauvegarder.

## Vérification
- [ ] `show ip ospf neighbor` : tous les voisins sont à l'état **FULL**.
- [ ] `show ip route` : les routes vers les réseaux distants apparaissent avec le code **O** (ou **O E2** pour les routes redistribuées) et non plus **S**.
- [ ] `show ip protocols` : bon router-id, bons réseaux annoncés, interfaces passives.
- [ ] PC1 → ping 10.0.0.5 et PC3 → ping 10.0.0.2 : succès.
- [ ] Test de résilience (facultatif) : couper puis rétablir un lien et observer la reconvergence.

## Pièges fréquents
- Une wildcard erronée (par exemple 0.0.0.255 sur un /30) fonctionne quand même, mais elle est imprécise et devient une source d'erreur.
- Annoncer dans OSPF des réseaux qui ne sont pas connectés au routeur (cas de R1 avec 20.0 et 50.0) n'a **aucun effet** (voir CONTEXT §6.5).
- Si des timers Hello ou Dead diffèrent, ou si l'area n'est pas la même des deux côtés, les routeurs ne deviennent jamais voisins.

## Livrables
- `fig-3.7`, `3.8`, `3.9` : configuration OSPF de R1, R2 et du Routeur Agence.
- `fig-3.10`, `3.11`, `3.12` : suppression des routes statiques.
- `fig-3.13` : `show ip ospf neighbor` + `section router ospf` + passive-interface.

## Journal
_(…)_
