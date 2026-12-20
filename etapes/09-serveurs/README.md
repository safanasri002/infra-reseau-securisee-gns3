# Étape 09 : Serveurs (Windows DHCP, Ubuntu Server, Web DMZ)

## Objectif
Mettre en service les trois serveurs de la maquette :
- **Windows Server (192.168.20.20)** : serveur DHCP du VLAN 5 (et éventuellement DNS) ;
- **Ubuntu Server (192.168.20.50)** : serveur interne, il servira d'hôte supervisé ;
- **Web Server (192.168.30.10)** : service HTTP dans la DMZ.

## Notions à comprendre
- **DHCP (DORA)** : Discover → Offer → Request → Ack. Le Discover est un **broadcast**, qui ne traverse pas un routeur.
- **Relais DHCP (`ip helper-address`)** : le Routeur Agence capte le broadcast sur Gi0/1.5 et le transmet en unicast au serveur 192.168.20.20, avec comme source 192.168.5.1. C'est pour cela que pfSense doit autoriser l'UDP 67 depuis 192.168.5.1.
- **Étendue (scope) DHCP** : plage d'adresses (par exemple 192.168.5.10 à .5.100), masque, passerelle (option 003 = 192.168.5.1), DNS (option 006). Windows choisit l'étendue d'après l'adresse du relais (giaddr).
- **DMZ** : le serveur Web est exposé, donc s'il est compromis, pfSense l'empêche de joindre le réseau interne.

## Tâches

### Windows Server
1. IP statique 192.168.20.20/24, passerelle 192.168.20.1.
2. Ajouter le rôle **DHCP Server**, puis l'autoriser.
3. Créer l'étendue `VLAN5` : 192.168.5.0/24, plage, exclusion de .1, passerelle 192.168.5.1.
4. (Facultatif) rôle DNS, pour justifier les règles du port 53.

### Routeur Agence
5. Sur Gi0/1.5 : `ip helper-address 192.168.20.20`.

### PC1
6. Passer de l'IP statique au DHCP (`ip dhcp` dans VPCS) et vérifier le bail obtenu.

### Ubuntu Server
7. IP statique 192.168.20.50/24, passerelle .20.1 (netplan sous 18.04).

### Web Server (DMZ)
8. IP statique 192.168.30.10/24, passerelle 192.168.30.1.
9. Lancer un service HTTP minimal (page `WebServer DMZ OK`). **Choisir le port 80** pour rester cohérent avec l'ACL et les tests, ou ajuster l'ACL et les règles pour 8080.
10. Test local avec `curl` depuis le serveur lui-même.

## Vérification
- [ ] PC1 obtient une adresse 192.168.5.x, avec la passerelle .5.1.
- [ ] Console DHCP Windows : le bail de PC1 apparaît dans *Address Leases*.
- [ ] Le Web Server répond à `curl http://127.0.0.1` en local.
- [ ] Depuis un client du VLAN : la page Web s'affiche (HTTP autorisé), mais le ping échoue (ICMP refusé).
- [ ] Depuis le Web Server : ping 192.168.20.20 échoue (DMZ vers interne bloqué).

## Pièges fréquents
- Un serveur DHCP Windows non **autorisé** ne distribue rien.
- Le pare-feu Windows bloque l'ICMP par défaut : un ping vers .20.20 peut échouer sans que pfSense soit en cause.
- Un service lancé avec `python3 -m http.server` s'arrête à la fermeture de la console. Pour un test durable, utilisez un service systemd ou Apache/Nginx.

## Livrables
- `fig-3.22` (console DHCP + IP du serveur), `fig-3.23` (`ip addr` + serveur HTTP + `curl`).

## Journal
_(…)_
