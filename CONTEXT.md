# CONTEXT : référence technique du projet

Ce fichier regroupe tout ce qu'il faut savoir pour réaliser la maquette. Si une valeur change pendant la réalisation, **mettez ce fichier à jour en premier**.

---

## 1. Environnement

| Élément | Valeur |
|--------|--------|
| Hôte | i9-13900H (14 cœurs), 24 Go de RAM, Windows 11 |
| Virtualisation | VMware Workstation + GNS3 VM |
| Simulateur | GNS3 |
| R1, R2 | Routeurs Cisco à interfaces FastEthernet (image Dynamips, par exemple c7200 ou c3725) |
| Routeur Agence | Cisco IOSv (`vios-adventerprisek9-m`) |
| Switch1, Switch2 | Cisco IOSvL2 (VLAN + trunk) |
| Switch3, 4, 5 | Switchs Ethernet simples (pas de VLAN) |
| Pare-feu | pfSense 2.6.0 (VM QEMU dans GNS3) |
| Postes | VPCS (PC1, PC2, PC3, PC-Admin) |
| Serveurs | Windows Server (DHCP), Ubuntu 18.04 (serveur interne), Ubuntu (Web DMZ) |
| Supervision | VM Ubuntu **hors GNS3** (Zabbix), reliée par un nœud Cloud (VMnet2) au Switch3 |

⚠ **24 Go de RAM, cela reste limité.** Windows Server et pfSense consomment beaucoup. Ne démarrez que les nœuds dont l'étape en cours a besoin.

---

## 2. Topologie logique

```
                         Cloud1 (externe)
                              |
 ADMIN ─ Switch4 ─┐           |
 SERVERS ─ Switch3 ┼─ pfSense ─(em0 WAN)─ R1 ─── R2 ─── Routeur Agence ─ Switch1 ═ Switch2
 DMZ ─ Switch5 ───┘   10.0.0.1/30   10.0.0.2  .5/.6   .100.1/.100.2   (trunk 5,10)
                                                                       PC1, PC2 (VLAN 5)
 Zabbix (VM hors GNS3) ─ Cloud2/VMnet2 ─ Switch3                       PC3 (VLAN 10)
```

Le chemin d'un paquet VLAN → DMZ est : **PC → Routeur Agence (ACL) → R2 → R1 → pfSense (règles) → Web Server**.

Il y a donc deux niveaux de filtrage : les ACL du routeur de l'agence, puis les règles pfSense.

---

## 3. Plan d'adressage

### Segments

| Zone | Réseau | Passerelle | Équipement passerelle | Switch |
|------|--------|-----------|------------------------|--------|
| VLAN 5 | 192.168.5.0/24 | 192.168.5.1 | Routeur Agence Gi0/1.5 | Switch1/2 |
| VLAN 10 | 192.168.10.0/24 | 192.168.10.1 | Routeur Agence Gi0/1.10 | Switch1/2 |
| SERVERS | 192.168.20.0/24 | 192.168.20.1 | pfSense em2 (OPT1) | Switch3 |
| DMZ | 192.168.30.0/24 | 192.168.30.1 | pfSense em3 (OPT2) | Switch5 |
| ADMIN | 192.168.50.0/24 | 192.168.50.1 | pfSense em1 (LAN) | Switch4 |

### Liaisons de transit (/30)

| Liaison | Côté A | Côté B |
|--------|--------|--------|
| pfSense – R1 | pfSense em0 10.0.0.1 | R1 Fa1/1 10.0.0.2 |
| R1 – R2 | R1 Fa1/0 10.0.0.5 | R2 Fa0/0 10.0.0.6 |
| R2 – Agence | R2 Fa1/0 192.168.100.1 | Agence Gi0/0 192.168.100.2 |

### Hôtes

| Hôte | IP | Passerelle | Remarque |
|------|----|-----------|----------|
| PC-Admin | 192.168.50.10/24 | .50.1 | statique |
| Windows Server | 192.168.20.20/24 | .20.1 | serveur DHCP pour le VLAN 5 |
| Zabbix (VM) | 192.168.20.30/24 | .20.1 | hors GNS3 |
| Ubuntu Server | 192.168.20.50/24 | .20.1 | hôte supervisé |
| Web Server | 192.168.30.10/24 | .30.1 | DMZ |
| PC1, PC2 | DHCP (VLAN 5) | .5.1 | adresse reçue du Windows Server |
| PC3 | 192.168.10.100/24 | .10.1 | statique |

### Router-ID OSPF

R1 = 1.1.1.1 · R2 = 2.2.2.2 · Routeur Agence = 3.3.3.3 · area 0

---

## 4. Routage

- **OSPF (area 0)** entre R1, R2 et le Routeur Agence. Il annonce les liens de transit et les VLAN 5 et 10.
- **pfSense ne fait pas d'OSPF.** Il faut donc :
  - sur **R1**, des routes statiques vers 192.168.20.0/24, 192.168.30.0/24 et 192.168.50.0/24 via 10.0.0.1 ;
  - pour que R2 et le Routeur Agence connaissent ces réseaux, soit les **redistribuer** dans OSPF depuis R1 (`redistribute static subnets`), soit une **route par défaut** annoncée par R1 (`default-information originate`), soit des routes statiques sur chaque routeur ;
  - sur **pfSense**, des routes statiques vers 192.168.5.0/24, 192.168.10.0/24 et 192.168.100.0/30 via la passerelle 10.0.0.2.
- Les interfaces des VLAN sur le Routeur Agence sont en **passive-interface** : aucun Hello OSPF n'est envoyé vers les postes.

---

## 5. Matrice des flux (politique cible)

Principe : **moindre privilège**. Tout ce qui n'est pas explicitement autorisé est refusé.

| Source | Destination | Politique | Appliquée par |
|--------|-------------|-----------|---------------|
| VLAN 5/10 | Windows Server 192.168.20.20 | DNS (53 TCP/UDP), HTTPS (443), DHCP (67), ICMP | pfSense (WAN) |
| VLAN 5/10 | Serveur : RDP 3389, SSH 22 | Refuser | pfSense (WAN) |
| VLAN 5/10 | DMZ 192.168.30.0/24 | HTTP/HTTPS uniquement | ACL Agence **+** pfSense |
| VLAN 5/10 | ADMIN 192.168.50.0/24 | Refuser | pfSense (WAN) |
| Externe | DMZ | Services publiés uniquement | pfSense |
| Externe | Réseaux internes | Refuser | pfSense |
| SERVERS | VLAN 5/10 | Refuser les connexions initiées par les serveurs | pfSense (OPT1) |
| SERVERS (Zabbix) | Internet | DNS, HTTP, HTTPS via la passerelle CLOUDADMIN_GW | pfSense (OPT1) |
| DMZ | Réseaux internes | Refuser | pfSense (OPT2) |
| DMZ | Extérieur | ICMP, DNS, HTTP | pfSense (OPT2) |
| ADMIN | Tout | Autorisé (administration) | pfSense (LAN) |

Rappels sur pfSense :
- Les règles s'appliquent **à l'entrée** de l'interface où le trafic arrive. Le trafic venant des VLAN entre par **em0 (WAN)**, c'est donc là qu'on place leurs règles.
- Les règles sont lues de haut en bas et **la première qui correspond l'emporte**. Placez les blocages avant les autorisations larges.
- pfSense est **stateful** : il n'est pas nécessaire d'écrire de règle pour les réponses.

---

## 6. Points d'attention

Ces points sont faciles à oublier, mais ils sont nécessaires pour que la maquette fonctionne :

1. **« Block private networks » sur le WAN de pfSense** : cette option est cochée par défaut et bloque tout le trafic 10.x et 192.168.x qui arrive sur em0. Il faut la décocher, sinon rien ne passe depuis les VLAN.
2. **DHCP à travers un routeur** : PC1 (VLAN 5) obtient son adresse auprès du Windows Server (192.168.20.20), qui se trouve sur un autre réseau. Il faut un **relais DHCP** (`ip helper-address`) sur Gi0/1.5, une **étendue 192.168.5.0/24** sur Windows et une règle pfSense qui autorise l'UDP 67 depuis 192.168.5.1.
3. **NAT sortant de pfSense** : vérifiez que le trafic interne → interne (VLAN ↔ SERVERS) n'est **pas** traduit par NAT, sinon les ACL et Zabbix voient la mauvaise adresse source.
4. **Port du serveur Web** : l'ACL et les tests attendent **HTTP 80 / HTTPS 443**. Le serveur doit donc écouter sur ces ports, pas sur 8080.
5. **Commandes `network` OSPF de R1** : 192.168.20.0 et 192.168.50.0 ne sont pas directement connectés à R1, donc les annoncer avec `network` n'a **aucun effet**. Utilisez la redistribution (voir §4).
6. **Agents Zabbix** : la capture 3.25 montre des hôtes « non disponibles ». Il faut installer et démarrer l'agent sur chaque hôte, autoriser le port **10050** de Zabbix vers les hôtes (et 10051 dans l'autre sens pour un agent actif) et renseigner `Server=192.168.20.30` dans la configuration de l'agent.
7. **Ordre de travail** : on configure d'abord le routage statique (étape 04) pour valider la connectivité, puis on passe à OSPF et on supprime les routes statiques devenues redondantes (étape 05).

---

## 7. Conventions

- Noms d'hôtes Cisco : `R1`, `R2`, `AGENCE`, `SW1`, `SW2`.
- Chaque interface porte une `description` (ex. `Vers_pfSense_em0`).
- Sauvegarde : `write memory` après chaque étape, et export `config.xml` de pfSense.
- Captures : `captures/fig-3.X-<sujet>.png`, avec les numéros de la liste de l'étape 12.
