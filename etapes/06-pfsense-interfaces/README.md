# Étape 06 : pfSense, installation et interfaces

## Objectif
Installer pfSense, attribuer et adresser ses quatre interfaces, puis rendre la WebGUI accessible depuis PC-Admin.

## Notions à comprendre
- **Affectation des interfaces** : au premier démarrage, la console demande quelle carte est le WAN, laquelle est le LAN, puis les OPT. Correspondance : em0 = WAN, em1 = LAN (ADMIN), em2 = OPT1 (SERVERS), em3 = OPT2 (DMZ).
- **WebGUI** : par défaut, elle n'est accessible que depuis le LAN. Comme le LAN est ADMIN, seul PC-Admin peut administrer le pare-feu, et c'est voulu.
- **Passerelle WAN** : si l'on définit une gateway sur le WAN, pfSense active le NAT sortant automatique sur ce WAN (voir CONTEXT §6.3).
- **VPCS ne fait pas de HTTP** : pour utiliser la WebGUI, PC-Admin doit être une vraie VM (Ubuntu Desktop ou petite distribution) ou passer par un poste relié via un Cloud.

## Tâches
1. Démarrer pfSense et l'installer sur disque (options par défaut).
2. Console, option 1 *Assign interfaces* : em0 → WAN, em1 → LAN, em2 → OPT1, em3 → OPT2.
3. Console, option 2 *Set interface IP address* :
   - WAN : 10.0.0.1/30, passerelle 10.0.0.2 ;
   - LAN : 192.168.50.1/24 (sans DHCP, PC-Admin est en statique) ;
   - OPT1 : 192.168.20.1/24 ;
   - OPT2 : 192.168.30.1/24.
4. Depuis PC-Admin (192.168.50.10), ouvrir `https://192.168.50.1` et terminer l'assistant.
5. Renommer OPT1 en `SERVERS` et OPT2 en `DMZ` (*Interfaces > OPTx > Description*), puis activer les interfaces.
6. **WAN > décocher « Block private networks » et « Block bogon networks »** (voir CONTEXT §6.1).

## Vérification
- [ ] Shell pfSense (option 8) → `ifconfig em0` … `em3` : chaque interface a la bonne adresse et le statut *active*.
- [ ] Ping depuis la console pfSense vers 10.0.0.2 (R1) : succès.
- [ ] Ping R1 → 10.0.0.1 : il peut échouer tant qu'aucune règle WAN n'autorise l'ICMP, c'est normal à ce stade.
- [ ] PC-Admin accède à la WebGUI.

## Livrables
- `fig-3.14` (`ifconfig em0` / `em1`), `fig-3.15` (`ifconfig em2` / `em3`).
- Tableau 3.7.
- Export : *Diagnostics > Backup & Restore* → `configs/pfsense-etape06.xml`.

## Journal
_(…)_
