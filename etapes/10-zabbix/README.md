# Étape 10 : Supervision avec Zabbix

## Objectif
Installer le serveur Zabbix sur la VM Ubuntu (192.168.20.30), le relier à la maquette et superviser les serveurs (Windows, Ubuntu Server, Web DMZ), et si possible les routeurs.

## Notions à comprendre
- **Architecture Zabbix** : serveur Zabbix + base de données (MySQL ou PostgreSQL) + interface Web (Apache/Nginx + PHP) sur la même VM. Des **agents** sont installés sur les hôtes supervisés.
- **Agent passif ou actif** : en mode passif, le serveur interroge l'agent sur le port **10050**. En mode actif, l'agent envoie ses données au serveur sur le port **10051**.
- **Hôte, modèle (template) et groupe** : on crée un hôte, on lui associe un modèle (par exemple *Linux by Zabbix agent* ou *Windows by Zabbix agent*) et on le range dans un groupe.
- **Disponibilité** : l'icône ZBX passe au vert quand l'agent répond, et au rouge quand il ne répond pas. La capture 3.25 doit montrer tous les hôtes disponibles.
- **ICMP et SNMP** : pour les routeurs Cisco, qui n'ont pas d'agent, on utilise le modèle *ICMP Ping* (disponibilité) ou SNMP (interfaces, CPU).
- **Pare-feu** : Zabbix est sur SERVERS et les hôtes sont sur SERVERS et sur la DMZ. Le flux SERVERS → DMZ sur le port 10050 doit donc être autorisé sur pfSense, et dans l'autre sens pour le port 10051 si l'agent est actif.

## Tâches
1. VM Zabbix : IP 192.168.20.30/24, passerelle 192.168.20.1, connectée à VMnet2 (Cloud2 → Switch3).
2. Installer Zabbix server, l'interface Web et l'agent en suivant la documentation officielle (dépôt Zabbix pour la version d'Ubuntu choisie), créer la base de données et finaliser l'assistant Web.
3. Installer l'agent Zabbix sur :
   - Ubuntu Server (192.168.20.50) ;
   - Web Server (192.168.30.10) ;
   - Windows Server (192.168.20.20), agent MSI.
   
   Dans chaque configuration d'agent : `Server=192.168.20.30`, `ServerActive=192.168.20.30`, `Hostname=` identique au nom déclaré dans Zabbix.
4. Ouvrir le port 10050 sur les pare-feu locaux (ufw, pare-feu Windows) et sur pfSense (OPT1 → DMZ, et la règle de retour si l'agent est actif).
5. Interface Web Zabbix : créer les hôtes `Ubuntu-Server`, `WebServer-DMZ` et `SRV`, avec le bon modèle et l'interface Agent (IP:10050).
6. (Facultatif) ajouter R1, R2 et le Routeur Agence avec le modèle *ICMP Ping*.
7. (Facultatif) créer un déclencheur ou une alerte et le tester en éteignant un hôte.

## Vérification
- [ ] *Surveillance > Hôtes* : tous les hôtes ont l'icône **ZBX verte**.
- [ ] *Dernières données* : des valeurs CPU, RAM et réseau remontent.
- [ ] Hôte éteint : un problème apparaît dans le tableau de bord, puis disparaît au redémarrage.

## Pièges fréquents
- Si le `Hostname` de l'agent ne correspond pas au nom de l'hôte dans Zabbix, les checks actifs échouent.
- Un agent qui écoute seulement sur 127.0.0.1 n'est pas joignable par le serveur.
- Une règle pfSense absente vers la DMZ laisse le Web Server en rouge.
- La VM Zabbix hors GNS3 reste injoignable si Cloud2 est relié à la mauvaise carte VMnet.

## Livrables
- `fig-3.24` (ajout d'un hôte), `fig-3.25` (liste des hôtes supervisés, **avec les hôtes disponibles**).

## Journal
_(…)_
