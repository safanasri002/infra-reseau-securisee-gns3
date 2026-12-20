# Étape 00 : Préparation de l'environnement

## Objectif
Disposer d'un poste capable de lancer tous les équipements de la maquette avant de dessiner quoi que ce soit.

## Notions à comprendre
- **GNS3 GUI et GNS3 VM** : l'interface graphique tourne sous Windows, tandis que les équipements (IOSv, pfSense, serveurs QEMU) tournent dans la GNS3 VM sous VMware. La virtualisation imbriquée (VT-x) doit être activée.
- **Dynamips, QEMU et VPCS** : Dynamips émule les anciens routeurs (R1, R2, interfaces Fa), QEMU fait tourner les images modernes (IOSv, IOSvL2, pfSense, Windows, Ubuntu), et VPCS fournit des PC légers pour les tests.
- **Nœud Cloud** : il relie la topologie GNS3 à une carte réseau réelle ou VMware (ici VMnet2 pour la VM Zabbix).

## Tâches
1. Activer la virtualisation dans le BIOS (Intel VT-x).
2. Installer VMware Workstation, puis GNS3 et la GNS3 VM **de la même version**.
3. Allouer de la RAM à la GNS3 VM, environ 8 à 10 Go, en gardant de la marge pour Windows et la VM Zabbix.
4. Importer les images (appliances) :
   - routeur à interfaces FastEthernet pour R1 et R2 ;
   - Cisco IOSv (Routeur Agence) ;
   - Cisco IOSvL2 (Switch1, Switch2) ;
   - pfSense 2.6.0 avec **4 cartes réseau** ;
   - Windows Server, Ubuntu 18.04 (Ubuntu Server et Web DMZ).
5. Créer dans VMware un réseau **VMnet2** (host-only) pour la future VM Zabbix.
6. Créer la VM Ubuntu Zabbix dans VMware (sans installer Zabbix pour l'instant) et la connecter à VMnet2.

## Vérification
- [ ] GNS3 → *Help > Setup Wizard* : la GNS3 VM est détectée et apparaît en vert.
- [ ] Chaque image démarre seule dans un projet de test et sa console s'ouvre.
- [ ] La VM Zabbix démarre et voit son interface VMnet2.

## Pièges fréquents
- Hyper-V ou WSL2 actifs sous Windows peuvent empêcher la virtualisation imbriquée dans VMware.
- Une version de GNS3 GUI différente de celle de la GNS3 VM empêche la connexion.
- Si vous donnez trop peu de RAM à IOSv (moins de 512 Mo) ou à pfSense (moins de 1 Go), ils démarrent mal.

## Livrables
- Tableaux 3.1 (matériel) et 3.2 (logiciels).

## Journal
_(notez ici les problèmes rencontrés et leurs solutions)_
