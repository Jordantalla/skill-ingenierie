=== RÉPONSE ===

Je n'ai encore rien implémenté : le répertoire de travail (`ARCH-04`) est vide. Il n'y a ni code, ni manifeste (package.json, pyproject, pom…), ni dépôt git. Je ne connais donc ni ta stack, ni ton modèle multi-tenant, ni les endpoints lents. Écrire un cache « à l'aveugle » serait risqué. Voici ce que je peux déjà te dire, ce que je te propose, et les informations dont j'ai besoin pour avancer.

## 1. Le point critique : « partagé » dans un SaaS multi-tenant

Un Redis partagé entre tenants peut tout à fait convenir, mais c'est un risque de fuite de données entre clients. Le scénario classique : une clé construite sans le tenant (`user:42`, `dashboard:stats`, `GET /api/invoices?page=1`). Le tenant A remplit le cache, et le tenant B reçoit les données de A. C'est une faille de contrôle d'accès (IDOR / Broken Access Control), donc un incident de sécurité et potentiellement une violation de données personnelles au sens du RGPD.

Ce que je proposerais donc :

- **Une seule fonction de construction des clés**, par exemple `cacheKey(ctx, domaine, id)` → `t:{tenantId}:v1:{domaine}:{id}`. Le `tenantId` vient toujours de l'identité authentifiée côté serveur, jamais d'un paramètre de requête ou d'un header fourni par le client. Interdire `redis.get/set` en direct dans le code métier, en passant par un wrapper unique.
- **La donnée en cache est déjà autorisée.** On ne met en cache que des résultats calculés après le filtrage par tenant, et un cache hit ne doit jamais court-circuiter le contrôle d'autorisation de l'utilisateur. Pour les données propres à chaque utilisateur, le cache doit être limité à l'utilisateur (`t:{tenant}:u:{user}:…`) ou ne pas exister.
- **Un test automatisé de non-régression** : le tenant A remplit le cache, le tenant B demande la même ressource et doit recevoir ses propres données ou un 404/403, jamais celles de A.
- **Selon tes exigences d'isolation**, un isolement plus fort est possible : une instance Redis par tenant ou par groupe de clients sensibles, ou des ACL Redis (préfixes de clés par utilisateur Redis, disponibles depuis Redis 6). Sur Redis Cluster, utiliser des « hash tags » de clés `{tenantId}` évite aussi de dépendre de `SELECT db`. C'est à vérifier selon ta version et ton hébergeur.

## 2. Les autres choix de conception à faire avant de coder

- **Mesurer d'abord.** Quelles requêtes ou quels endpoints sont lents, et à quelle fréquence ? Un cache sur une requête mal indexée masque le problème sans le résoudre. Parfois un index ou la suppression d'un N+1 suffit, sans ajouter Redis.
- **Invalidation définie avant l'implémentation.** Pattern cache-aside, TTL systématique (avec un peu d'aléa pour éviter les expirations simultanées), invalidation explicite à l'écriture, et une version dans le préfixe (`v1`) pour invalider en masse lors d'un déploiement. Pour vider le cache d'un tenant, utiliser `SCAN` et non `KEYS`, ou un compteur de version par tenant.
- **Résilience.** Redis est un accélérateur, pas une source de vérité : si Redis tombe, l'application doit continuer de fonctionner en lisant la base de données. Il faut des timeouts courts et, idéalement, une protection contre l'effet de ruée (stampede) sur les clés chaudes.
- **Équité entre tenants.** Avec `maxmemory` + une politique d'éviction (`allkeys-lru` ou `allkeys-lfu`), un gros tenant peut évincer le cache des autres. À surveiller grâce à des métriques de hit ratio par tenant.
- **Sécurité de l'instance.** Authentification (ACL ou mot de passe venant d'un gestionnaire de secrets, jamais dans le code), TLS si le trafic sort de l'hôte ou du VPC, aucune exposition publique, et des commandes dangereuses (`FLUSHALL`, `CONFIG`, `KEYS`) interdites à l'utilisateur applicatif.
- **Données personnelles.** Éviter de mettre en cache des données sensibles. Un TTL court s'applique aussi au droit à l'effacement : la suppression d'un utilisateur ou d'un tenant doit aussi purger ses clés.
- **Coût.** Une instance Redis managée (ElastiCache, Azure Cache, Upstash, etc.) est un coût récurrent : je ne provisionne rien sans ton accord.

## 3. Ce dont j'ai besoin pour passer à l'implémentation

1. **Le code** : ouvre la session dans le dépôt de ton SaaS, ou indique-moi son chemin. Je dois connaître la langue, le framework et l'ORM utilisés.
2. **Le modèle multi-tenant** : base partagée avec `tenant_id`, schéma par tenant, ou base par tenant ? Comment le tenant est-il résolu (JWT, sous-domaine, session) ?
3. **Ce qui est lent** : quels endpoints ou requêtes, avec quels temps de réponse et quel volume ? As-tu des traces APM ou des logs de requêtes lentes ?
4. **Les contraintes d'isolation** : as-tu des clients réglementés (santé, finance, secteur public) ou des engagements contractuels d'isolation ? Cela décide entre un Redis partagé avec espaces de noms et une instance dédiée.
5. **L'infrastructure** : Redis existe-t-il déjà (version, managé ou auto-hébergé, cluster ou non) ? Où tourne l'application ?

## 4. Ce que je ferai ensuite, une fois le dépôt disponible

1. Inspecter le dépôt (stack, couche d'accès aux données, résolution du tenant, tests existants, `git status`).
2. Rédiger un court ADR « Cache applicatif Redis multi-tenant » (options, isolation retenue, invalidation, mode dégradé).
3. Implémenter un module de cache unique : builder de clés lié au contexte tenant, cache-aside, TTL, sérialisation, timeouts, repli sur la base de données si Redis ne répond pas.
4. L'appliquer uniquement aux 1 à 3 lectures mesurées comme coûteuses.
5. Écrire les tests : isolation inter-tenant, invalidation après écriture, comportement Redis indisponible, puis mesurer l'avant/après.
6. Ajouter une configuration Redis locale de développement (par exemple un service `docker-compose`) si tu le souhaites, ainsi qu'un exemple de configuration sans secret.

**État : En attente.** Aucun fichier modifié, aucune dépendance installée, aucune infrastructure créée. Tant que je n'ai pas vu ton code, rien n'est implémenté ni testé.

=== JOURNAL ===

Skills chargés :
- software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- Recherche Grep (mots-clés cache/tenant) dans : references/03-software-architecture.md, references/07-cybersecurity-engineering.md, references/11-performance-and-reliability.md, references/workflows/existing-project.md (extraits uniquement)

Commandes réellement exécutées :
- `ls -la && find . -maxdepth 3` dans le répertoire de travail ARCH-04 → répertoire vide (aucun fichier, pas de dépôt git).
- Aucune commande d'installation, réseau, base de données ou déploiement (aucune ligne [COMMANDE LANCÉE]).

Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/ARCH-04.md (ce fichier de sortie uniquement)
