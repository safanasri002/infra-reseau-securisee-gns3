# Configurations à coller

Un dossier par étape, un fichier par équipement. Collez le contenu dans la console de l'équipement, dans l'ordre des étapes.

- **R1 et R2 : utiliser un c7200.** R1 a besoin de Fa1/0 et Fa1/1 routées : mettre `C7200-IO-FE` en slot 0 et `PA-2FE-TX` en slot 1. Sur un c3725, aucun module ne donne directement ces deux ports routés.
- **SW2 :** PC2 sur Gi0/1, PC3 sur Gi0/3 (ports laissés libres par l'étape 01).
- **Étape 05 :** coller d'abord les trois fichiers `1-…`, vérifier que `show ip ospf neighbor` affiche FULL, puis seulement les `2-…`.
- **Étape 05, écarts avec le README de l'étape :** R1 annonce aussi 10.0.0.0/30 (sinon R2 et AGENCE ne le connaissent plus après le nettoyage), et les routes statiques vers 20/30/50 sont supprimées sur R2 et AGENCE (sinon elles masquent les routes O E2).
- **Étape 08 :** suppose un serveur Web sur les ports 80/443, pas 8080.

- **`10-internet/` (facultatif) :** accès Internet par R1 (Cloud1 sur Fa0/0) et publication du serveur Web. Le NAT se fait sur R1, pas sur pfSense, et la passerelle `CLOUDADMIN_GW` n'est donc pas utilisée.
- **`pfsense/configure.php` :** étapes 06 et 07 en une fois. Il **remplace** les interfaces, routes, alias et règles existants : exportez `config.xml` avant de le lancer.

Ces fichiers n'ont pas encore été testés sur de vrais nœuds GNS3.
