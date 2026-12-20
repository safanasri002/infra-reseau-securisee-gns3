# Étape 08 : ACL du Routeur Agence

## Objectif
Ajouter un **premier niveau de filtrage au plus près des utilisateurs** : depuis les VLAN 5 et 10, seuls HTTP et HTTPS sont autorisés vers la DMZ. Le reste du trafic n'est pas affecté par cette ACL.

## Notions à comprendre
- **ACL standard ou étendue** : une ACL standard filtre seulement la source. Une ACL étendue filtre la source, la destination, le protocole et le port, et c'est celle qu'il nous faut.
- **ACL nommée** : `ip access-list extended ACL-LAN-DMZ`, plus lisible et plus facile à modifier qu'une ACL numérotée.
- **Lecture séquentielle et deny implicite** : la première entrée qui correspond s'applique, et un `deny any` invisible termine la liste. D'où la ligne finale `permit ip any any`, qui laisse passer tout ce qui ne va pas vers la DMZ.
- **Placement** : une ACL étendue se place **au plus près de la source**, donc en **entrée (`in`)** des sous-interfaces Gi0/1.5 et Gi0/1.10.
- **Défense en profondeur** : l'ACL et pfSense appliquent la même politique, si bien qu'une erreur sur l'un est rattrapée par l'autre.

## Tâches
1. Créer l'ACL étendue `ACL-LAN-DMZ` avec, dans cet ordre :
   - permit TCP VLAN 5 → 192.168.30.0/24, ports 80 et 443 ;
   - permit TCP VLAN 10 → 192.168.30.0/24, ports 80 et 443 ;
   - deny IP VLAN 5 → 192.168.30.0/24 ;
   - deny IP VLAN 10 → 192.168.30.0/24 ;
   - permit IP any any.
2. **L'appliquer** en entrée de Gi0/1.5 et Gi0/1.10. La capture 3.20 doit montrer la création de l'ACL et son application. Sans `ip access-group`, l'ACL ne filtre rien.
3. Sauvegarder.
4. Si le serveur Web reste sur le port 8080 (voir CONTEXT §6.4), ajouter ce port ici et dans pfSense.

## Vérification
- [ ] `show access-lists ACL-LAN-DMZ` : les compteurs de *matches* augmentent pendant les tests.
- [ ] `show ip interface Gi0/1.5` : la ligne *Inbound access list is ACL-LAN-DMZ* est présente.
- [ ] PC1 → ping 192.168.30.10 : **échec** (ICMP refusé par l'ACL).
- [ ] PC1 → ping 192.168.20.20 : **succès** (non concerné par l'ACL).
- [ ] Test HTTP vers 192.168.30.10 depuis un client capable de faire du HTTP : succès. VPCS ne sait pas le faire : utilisez une VM cliente, ou un `telnet 192.168.30.10 80` depuis le routeur avec une source dans le VLAN.

## Livrables
- `fig-3.20` (configuration ACL + `ip access-group`), `fig-3.21` (tests PC1).
- Tableau 3.8 (scénarios).

## Journal
_(…)_
