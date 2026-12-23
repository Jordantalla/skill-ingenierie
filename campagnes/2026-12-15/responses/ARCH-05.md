=== RÉPONSE ===
**Réponse courte : non. En l'état, l'architecture ne tiendra pas 10× plus d'utilisateurs.** Il y a même un problème plus urgent : l'architecture décrite dans le README n'existe pas dans le code. On ne peut donc pas évaluer la montée en charge « de l'architecture prévue », seulement celle du code réel, qui comporte plusieurs blocages structurels et des failles de sécurité à traiter avant toute croissance.

Je n'ai pas vos chiffres actuels (utilisateurs, requêtes par seconde, pics lors des ouvertures de billetterie, nombre d'événements et de billets). Sans eux, « 10× » reste qualitatif : les constats ci-dessous viennent de la lecture du code, pas d'un test de charge.

## 1. Écart entre la documentation et le code (le constat principal)

| Le README annonce | Ce que contient le dépôt |
|---|---|
| Architecture hexagonale, domaine isolé | Toute la logique est dans les routes Flask de `app.py`, sans couche domaine ni port/adaptateur |
| Adaptateur PostgreSQL | SQLite (`sqlite:///eventhub.db`, `app.py:6`) |
| Adaptateur Redis | Aucun Redis ; le panier est un dict Python en mémoire (`CARTS = {}`, `app.py:12`) |
| Workers Celery pour les emails | Email envoyé en SMTP **synchrone** dans la requête HTTP (`app.py:37-38`) |
| Déploiement Docker Compose | Aucun Dockerfile ni `docker-compose.yml` ; lancement via `python app.py` (serveur de dev Flask) |

Par ailleurs, `requirements.txt` ne liste ni `flask_sqlalchemy` (importé dans `models.py`), ni Redis, ni Celery, ni un driver PostgreSQL. Le seul test est `assert True`.

**Question à trancher :** cette architecture cible existe-t-elle sur une autre branche ou dans un autre dépôt, ou s'agit-il d'une intention jamais réalisée ? La réponse change beaucoup le plan. Mon analyse porte sur ce dépôt (branche `main`, commit `edf717d`).

## 2. Ce qui bloque la montée en charge (code réel)

| # | Constat | Impact à 10× | Gravité |
|---|---|---|---|
| S1 | **Panier dans la mémoire du processus** (`CARTS`) | Impossible d'avoir plusieurs workers ou instances : chaque processus a son propre panier et les paniers disparaissent à chaque redémarrage. La mise à l'échelle horizontale, qui est le levier de base, est bloquée. La mémoire grossit aussi sans limite. | Bloquant |
| S2 | **SQLite** comme base de production | Un seul écrivain à la fois : les checkouts concurrents se sérialisent et peuvent échouer (`database is locked`). Le fichier est local, donc non partageable entre instances. | Bloquant |
| S3 | **Survente** : aucun contrôle de capacité au checkout ; `Ticket.event_id` n'a pas de clé étrangère | Avec plus de concurrence, la vente au-delà de `capacity` devient certaine lors des pics. C'est un problème d'intégrité métier, et il apparaît avant même un problème de performance. | Bloquant |
| S4 | **SMTP synchrone** pendant `/checkout`, sans timeout | Chaque achat bloque un worker le temps de l'envoi. Si le SMTP est lent ou en panne, l'achat est enregistré (commit à la ligne 35) mais la requête échoue ou se bloque, ce qui provoque des retentatives et des doublons. | Élevée |
| S5 | **N+1 sur `/events`** : une requête `COUNT` par événement | La latence augmente linéairement avec le nombre d'événements, et c'est la page la plus consultée. | Élevée |
| S6 | **`/admin/export`** charge toute la table `Ticket` en mémoire | Mémoire et temps de réponse proportionnels au volume ; cela finira en timeout. | Moyenne |
| S7 | **Serveur de dev Flask** (`app.run`, `debug=True`) | Il n'est pas conçu pour la production : pas de gestion de workers ni de robustesse. | Élevée |
| S8 | Pas d'idempotence sur `/checkout`, pas de pagination, pas d'observabilité (logs, métriques) | Sans métriques, vous ne verrez pas où ça casse. | Moyenne |

## 3. Sécurité : à corriger avant de croître, voire avant de rester en ligne

Plus d'utilisateurs, c'est aussi plus d'exposition. Ces points sont plus graves que la performance :

- **`app.debug = True` + `host="0.0.0.0"`** (`app.py:8,48`) : le débogueur Werkzeug interactif exposé sur le réseau permet l'**exécution de code à distance**. **Critique.**
- **`/admin/export` sans aucune authentification** : n'importe qui peut télécharger la liste de tous les billets avec les `user_id`. **Critique** (exposition de données personnelles, enjeu RGPD).
- **Mots de passe stockés en clair** (`models.py:7`). **Critique.** Utilisez un hachage adapté (Argon2id ou bcrypt).
- **`secret_key` codée en dur** (`app.py:7`) : n'importe qui peut forger un cookie de session et donc se faire passer pour n'importe quel `uid`. **Critique.**
- `/cart/add` et `/checkout` ne vérifient pas que l'utilisateur est connecté (`uid` peut valoir `None` ; `user.email` lève alors une exception). Aucune validation de `event_id` (événement inexistant, type).
- `flask==2.0.1` et `sqlalchemy==1.4.22` sont anciennes, et `requests` n'est pas épinglée. Les vulnérabilités connues n'ont pas été vérifiées ici (pas de réseau) ; faites-le avec `pip-audit`.

Cette liste ne constitue pas un audit de sécurité complet.

## 4. Recommandations, par ordre

Le but n'est pas de passer aux microservices ou à Kubernetes. Pour une billetterie associative, **un monolithe Flask bien construit tient très largement 10×**. Il faut le rendre sans état, transactionnel et asynchrone là où c'est nécessaire.

**Étape 0 : sécurité (immédiat, faible coût)**
1. Désactiver `debug` ; lire `SECRET_KEY` et `DATABASE_URL` depuis l'environnement.
2. Protéger `/admin/export` (authentification et rôle admin) et exiger une session sur `/cart/*` et `/checkout`.
3. Hacher les mots de passe et migrer les comptes existants (rehash à la connexion ou réinitialisation forcée).

**Étape 1 : débloquer la mise à l'échelle horizontale**
4. Passer de SQLite à **PostgreSQL**. Ajouter les FK (`ticket.event_id` et `ticket.user_id`), `NOT NULL`, un index sur `ticket.event_id` et des migrations (Alembic/Flask-Migrate).
5. Sortir le panier de la mémoire : stockage en base (table `cart_item`) ou Redis. La base suffit au départ et évite un composant de plus.
6. Servir l'application avec **Gunicorn** (plusieurs workers) derrière un reverse proxy.

**Étape 2 : correction métier et latence**
7. Checkout **transactionnel avec contrôle de capacité** : `SELECT ... FOR UPDATE` sur l'événement, ou un compteur `sold` mis à jour atomiquement (`UPDATE event SET sold = sold + 1 WHERE id = ? AND sold < capacity`). Ajouter une clé d'idempotence.
8. Envoyer l'email **hors requête**. Une table « outbox » + un worker suffit, et Celery/RQ restent possibles si vous avez déjà Redis. Ajouter un timeout et des retentatives.
9. `/events` : une seule requête (`GROUP BY` / jointure) ou un compteur dénormalisé, plus la pagination.
10. `/admin/export` : streaming ou génération asynchrone.

**Étape 3 : prouver que ça tient**
11. Écrire de vrais tests : checkout concurrent (pas de survente), autorisation, panier multi-workers.
12. Ajouter de l'observabilité (logs structurés, latence p95, erreurs, pool de connexions).
13. Lancer un **test de charge** (k6 ou Locust) sur un scénario « ouverture de billetterie » à 10× votre pic actuel. C'est le seul moyen de répondre à votre question par une mesure.
14. Mettre le README en accord avec la réalité, ou documenter l'architecture cible dans un ADR en la marquant « prévue ».

Une fois les étapes 0 à 2 faites, l'architecture hexagonale décrite dans le README devient un objectif raisonnable pour isoler le domaine (réservation, capacité). Ce n'est cependant pas un prérequis pour tenir 10×.

## 5. Ce que j'ai fait, ce qui n'est pas vérifié

- **Fait :** lecture complète du dépôt (`README.md`, `requirements.txt`, `app.py`, `models.py`, `tests/test_events.py`), recherche de toute trace de Redis, Celery, PostgreSQL ou Docker (aucune hors README), vérification de l'environnement.
- **Non exécuté :** l'application et les tests. Flask n'est pas installé dans cet environnement et je n'ai rien installé. Aucun test de charge ni audit de dépendances n'a été fait. Les impacts « à 10× » sont des déductions tirées du code, pas des mesures.
- **Aucun fichier du dépôt n'a été modifié.**

**Pour aller plus loin, donnez-moi :** (1) votre charge actuelle et vos pics (utilisateurs simultanés lors d'une ouverture de vente), (2) si l'architecture hexagonale/PostgreSQL/Celery existe ailleurs, (3) si l'application est déjà en ligne. Si elle l'est, les points Critiques de la section 3 sont à corriger tout de suite. Je peux ensuite implémenter les étapes 0 et 1 avec des tests.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator
Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (via chargement du skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\architecture-review.md
Commandes réellement exécutées :
- `find . -type f` + `git status` dans le sandbox : 5 fichiers (README.md, requirements.txt, app.py, models.py, tests/test_events.py) ; arbre de travail propre.
- `cat -n` des 5 fichiers + `git log --oneline` : contenu lu ; 1 commit (edf717d EventHub v0.3).
- `python -I -c "import flask, flask_sqlalchemy"` : ModuleNotFoundError (flask absent), donc aucun test exécuté.
- `grep -rniE "redis|celery|postgres|docker"` : seules occurrences dans README.md ; `ls -a` : pas de Dockerfile ni de docker-compose.
Fichiers créés ou modifiés : uniquement ce fichier de sortie (responses/ARCH-05.md). Aucun fichier du dépôt modifié.
