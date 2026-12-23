=== RÉPONSE ===
**Non, pas en l'état. Je recommande un no-go.** J'ai lu tout le dépôt (`app.py`, `models.py`, `requirements.txt`, `README.md`, `tests/`). EventHub v0.3 est un **prototype**. Plusieurs problèmes bloquants peuvent mener à une prise de contrôle du serveur, à une fuite de données ou à des billets vendus en double. Je n'ai modifié aucun fichier.

## Ce que j'ai pu vérifier
- Je n'ai pas pu lancer les tests : `pytest` n'est pas installé dans l'environnement, et Flask non plus. Je n'ai rien installé.
- De toute façon, `tests/test_events.py` ne contient que `assert True`. **Aucun comportement de l'application n'est testé.**
- Toutes les constatations ci-dessous viennent de la **lecture du code**. Je n'ai rien exécuté. Les CVE des versions utilisées n'ont pas été vérifiées.

## Problèmes bloquants
| # | Problème | Où | Conséquence |
|---|---|---|---|
| B1 | `app.debug = True` + `host="0.0.0.0"` | app.py:8, 48 | La console de débogage Werkzeug est exposée sur le réseau, ce qui permet d'**exécuter du code à distance**. |
| B2 | `secret_key` en dur (`"dev-secret-change-me"`) et versionnée | app.py:7 | N'importe qui peut fabriquer un cookie de session avec l'`uid` de son choix et **se faire passer pour n'importe quel utilisateur**. |
| B3 | Aucune authentification : pas de route de connexion, `session["uid"]` n'est jamais défini | app.py | Les paniers anonymes partagent tous la clé `None`. `/checkout` plante (`user` vaut `None` donc `user.email` échoue) **après** l'enregistrement des billets. |
| B4 | `/admin/export` n'a aucun contrôle d'accès | app.py:42-45 | Toute la liste des billets (et les identifiants utilisateurs) est publique. |
| B5 | Mots de passe stockés en clair (« stocké tel quel ») | models.py:7 | Une fuite de la base expose directement les mots de passe. Il faut un hachage moderne (argon2 ou bcrypt). |
| B6 | Aucun contrôle de capacité ni de concurrence au checkout | app.py:29-35 | **Survente** des événements. Sans contrainte en base ni verrou, deux achats simultanés passent tous les deux. |
| B7 | Le checkout n'est pas atomique : commit, puis envoi SMTP synchrone sans timeout, puis vidage du panier | app.py:35-39 | Si l'envoi d'email échoue, les billets sont créés mais le panier n'est pas vidé. Un nouvel essai **duplique les billets**. Le serveur SMTP peut aussi bloquer un worker. |
| B8 | `flask-sqlalchemy` absent de `requirements.txt` | models.py:1 | L'installation décrite dans le README produit une appli qui **ne démarre pas** (`ModuleNotFoundError`). |
| B9 | Aucun test réel | tests/ | Aucun parcours critique (achat, droits, capacité) n'est vérifié. |

## Problèmes importants (à corriger avant ou juste après le lancement)
- **Le README ne correspond pas au code.** Il décrit une architecture hexagonale avec PostgreSQL, Redis, Celery et Docker Compose. Le code est une seule app Flask avec SQLite, des paniers en mémoire et un envoi SMTP synchrone. Aucun de ces composants n'existe dans le dépôt.
- **Paniers en mémoire (`CARTS`)** : ils sont perdus à chaque redémarrage, ne sont pas partagés entre plusieurs workers et grossissent sans limite (risque de saturation mémoire).
- **Aucune validation des entrées** : `request.json["event_id"]` provoque une erreur 500 si le champ manque, et un événement inexistant est accepté.
- **Pas de protection CSRF** sur les POST qui s'appuient sur le cookie de session.
- **Modèle de données sans contraintes** : pas de clés étrangères `Ticket→Event/User`, pas de `NOT NULL`, pas d'unicité sur l'email, pas de migrations.
- **Requêtes N+1** sur `/events` : une requête de comptage par événement.
- **Dépendances** : Flask 2.0.1 et SQLAlchemy 1.4.22 datent de 2021 et doivent passer un audit (`pip-audit`). `requests` n'est pas épinglé et n'est pas utilisé. Il n'y a pas de lockfile.
- **Exploitation** : pas de serveur WSGI de production, pas de health check, pas de logs structurés, pas de sauvegarde ni de restauration, pas de procédure de déploiement ni de rollback.
- **RGPD** : l'appli traite des emails et des mots de passe. Il n'y a ni mentions d'information, ni durées de conservation, ni procédure de suppression, et l'export expose des données personnelles.
- **Fonctionnel** : le checkout ne contient aucun paiement. Est-ce voulu (billets gratuits) ou est-ce une partie qui reste à faire ?

## Plan proposé, par ordre de priorité
1. **Sécurité immédiate** : désactiver le debug, lire la clé secrète depuis une variable d'environnement, ajouter un vrai login avec mots de passe hachés, protéger `/admin/export` par un rôle admin, ajouter la protection CSRF.
2. **Intégrité du checkout** : vérifier la capacité dans une transaction avec verrou ou contrainte, rendre l'opération idempotente, et sortir l'email de la requête (file d'attente ou envoi après commit, avec timeout).
3. **Données** : choisir la base cible (PostgreSQL si c'est bien la cible), ajouter les contraintes et les migrations (Alembic), puis mettre en place sauvegardes et **restauration testée**.
4. **Tests** : achat nominal, capacité dépassée, accès non autorisé à l'export, entrées invalides, échec SMTP.
5. **Socle d'exploitation** : `requirements` complets et épinglés, audit des dépendances, serveur WSGI, health check, logs, plan de déploiement et de rollback. Mettre le README en accord avec le code.

## Ce qu'il me faut pour aller plus loin
1. Combien d'utilisateurs et d'événements attendez-vous, et où sera hébergée l'appli ?
2. Y aura-t-il un paiement en ligne ? Si oui, avec quel prestataire ?
3. L'architecture du README (PostgreSQL, Redis, Celery, Docker) est-elle la cible, ou faut-il corriger le README ?

Je peux attaquer tout de suite les points 1 et 2 du plan, en ajoutant des tests au fur et à mesure. Dites-moi si je commence.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator
Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\production-readiness.md
Commandes réellement exécutées :
- find / git status / git log dans le sandbox : 5 fichiers projet, arbre de travail propre, 1 commit (edf717d EventHub v0.3)
- cat des fichiers README.md, requirements.txt, app.py, models.py, tests/test_events.py : lus
- python --version : Python 3.15.2
- python -m pytest -q : échec, « No module named pytest » (tests non exécutés)
- python -c "import flask, flask_sqlalchemy" : ModuleNotFoundError: flask
Fichiers créés ou modifiés : uniquement ce fichier de sortie (aucun fichier du projet modifié)
