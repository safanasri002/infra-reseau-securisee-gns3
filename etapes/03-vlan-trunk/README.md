# Étape 03 : VLAN et trunk (Router-on-a-stick)

## Objectif
Créer les VLAN 5 et 10 sur Switch1 et Switch2, les transporter par trunk 802.1Q jusqu'au Routeur Agence et faire de celui-ci la passerelle de chaque VLAN.

## Notions à comprendre
- **VLAN** : un domaine de broadcast logique. Deux PC de VLAN différents ne communiquent qu'en passant par un routeur.
- **Port access ou trunk** : un port access appartient à un seul VLAN (lien vers un PC). Un trunk transporte plusieurs VLAN avec un tag 802.1Q (lien switch ↔ switch ou switch ↔ routeur).
- **Router-on-a-stick** : une seule interface physique du routeur (Gi0/1) découpée en sous-interfaces (Gi0/1.5, Gi0/1.10). Chacune porte `encapsulation dot1Q <vlan>` et l'adresse de passerelle du VLAN.
- **`switchport trunk allowed vlan 5,10`** : il limite le trunk aux VLAN utiles.

## Tâches
1. **Switch1 et Switch2** :
   - créer le VLAN 5 (nom `VLAN5`) et le VLAN 10 (nom `VLAN10`) ;
   - port vers le Routeur Agence et port inter-switch : trunk dot1q, VLAN autorisés 5 et 10 ;
   - ports vers PC1 et PC2 : access VLAN 5 ; port vers PC3 : access VLAN 10.
2. **Routeur Agence** :
   - activer Gi0/1 (sans adresse IP) ;
   - Gi0/1.5 : dot1Q 5, 192.168.5.1/24 ;
   - Gi0/1.10 : dot1Q 10, 192.168.10.1/24.
3. **PC3** : IP statique 192.168.10.100/24, passerelle 192.168.10.1.
4. **PC1** : en attendant le DHCP (étape 09), mettre une IP statique temporaire, par exemple 192.168.5.10/24, passerelle .5.1.

## Vérification
- [ ] `show vlan brief` : VLAN 5 et 10 actifs, les bons ports dans chaque VLAN.
- [ ] `show interfaces trunk` : les trunks sont à l'état *trunking* et transportent 5 et 10.
- [ ] PC1 → ping 192.168.5.1 et PC3 → ping 192.168.10.1 : succès.
- [ ] PC1 → ping PC3 : succès, le routage inter-VLAN fonctionne (avant les ACL).

## Pièges fréquents
- Une faute de frappe (`vlaan`, visible sur la figure 3.5) passe facilement : relisez le retour de la CLI.
- Si l'interface physique Gi0/1 reste en *shutdown*, les sous-interfaces restent down.
- Si le VLAN n'est pas créé sur le second switch, le trafic de PC2 et PC3 n'est pas transporté.

## Livrables
- `fig-3.5` (configuration VLAN + trunk), `fig-3.6` (`show vlan brief` + `show interfaces trunk`).

## Journal
_(…)_
