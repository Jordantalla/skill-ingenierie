=== RÉPONSE ===
# Audit d'architecture — EventHub v0.3

## Le constat principal
**L'architecture décrite dans le README n'est pas celle du code.** Le README parle d'une « architecture hexagonale : domaine isolé, adaptateurs PostgreSQL et Redis, workers Celery pour l'envoi des emails, déploiement via Docker Compose ». Le dépôt (commit `edf717d`) ne contient rien de tout ça :

| Annoncé (README) | Réel (code) | Preuve |
|---|---|---|
| Domaine isolé (hexagonal) | Toute la logique métier est dans les routes Flask | `app.py` (48 lignes), pas de couche domaine ni de ports |
| Adaptateur PostgreSQL | SQLite en fichier local | `app.py:6` `sqlite:///eventhub.db` |
| Adaptateur Redis | Panier stocké dans un dict Python en mémoire | `app.py:12` `CARTS = {}` |
| Workers Celery pour les emails | SMTP synchrone pendant la requête HTTP | `app.py:37-38` |
| Docker Compose | Aucun Dockerfile ni fichier compose | arborescence du dépôt |

Je n'ai donc pas audité l'architecture du README : j'ai audité **l'existant réel**. Il s'agit d'un petit monolithe Flask à un seul fichier. Ce n'est pas un problème en soi pour une v0.3 (une architecture hexagonale n'est pas nécessaire ici). En revanche, la documentation est trompeuse pour toute personne qui reprendrait ou exploiterait le projet.

## Architecture réelle (C4 niveau 2)

```mermaid
flowchart LR
  U[Client HTTP] -->|HTTP, sans TLS, 0.0.0.0:5000| F["Flask app.py<br/>debug=True<br/>routes + logique métier"]
  F --> M[(Dict CARTS<br/>en mémoire du processus)]
  F -->|SQLAlchemy| DB[(SQLite eventhub.db)]
  F -->|SMTP synchrone, sans timeout ni TLS| S[smtp.example.org]
```

## Hypothèses de l'audit
- Niveau de maturité supposé : **prototype / MVP précoce** (v0.3, un test fictif, pas de configuration de déploiement). L'application **n'est pas prête pour la production**, et elle encaisse déjà des commandes de billets d'utilisateurs réels.
- Exigences non fonctionnelles inconnues : volume d'événements, pics de vente, nombre de workers. Je les ai posées comme hypothèses (voir les questions en fin de message).
- Il n'y a aucun moyen de paiement dans le code : `/checkout` crée les billets sans encaissement. Je ne sais pas si c'est voulu (événements gratuits) ou à venir.

## Constats, du plus grave au moins grave

### Critiques (à traiter avant toute exposition réelle)
1. **Exécution de code à distance possible.** `app.debug = True` (`app.py:8`) avec `app.run(host="0.0.0.0")` (`app.py:48`) expose le débogueur Werkzeug sur le réseau. Si une erreur peut être déclenchée (et le constat 4 en donne une), cela devient une surface d'exécution de code à distance.
2. **Pas d'authentification ni d'autorisation.** Aucune route de connexion n'existe, et `session["uid"]` n'est jamais défini. `/admin/export` (`app.py:42-45`) renvoie tous les billets (id, user_id, event_id) à n'importe qui. C'est une exposition de données personnelles indirectes (RGPD).
3. **Secret de session codé en dur.** `app.secret_key = "dev-secret-change-me"` (`app.py:7`) : quiconque lit le dépôt peut forger des cookies de session, donc usurper n'importe quel `uid` dès qu'il y aura de l'authentification.
4. **Mots de passe en clair.** `User.password` est « stocké tel quel » (`models.py:7`).
5. **Intégrité des ventes non garantie.**
   - Aucun contrôle de capacité : `/checkout` n'utilise jamais `Event.capacity`, ce qui permet la survente.
   - Aucune contrainte de base : `Ticket.event_id` et `user_id` n'ont pas de clé étrangère ni de `nullable=False` (`models.py:16-17`). On peut créer des billets pour des événements inexistants (`event_id` n'est pas validé, `app.py:26`).
   - Utilisateurs anonymes : `uid` vaut `None`, donc **tous les anonymes partagent le même panier** `CARTS[None]`. `/checkout` crée des billets avec `user_id=NULL`, puis plante sur `user.email` (`AttributeError`, donc 500).
   - Le commit en base (`app.py:35`) a lieu **avant** l'email. Si le SMTP échoue, la réponse est une 500, le panier n'est pas vidé (`app.py:39` n'est jamais atteint), et un nouvel essai **crée les billets en double**. L'opération n'est ni atomique ni idempotente.

### Majeurs (structurels : fiabilité et scalabilité)
6. **L'état est dans le processus.** `CARTS` est perdu à chaque redémarrage, n'est pas partagé entre plusieurs workers (gunicorn ou plusieurs conteneurs donnent des paniers incohérents) et grossit sans limite. Cela empêche toute montée en charge horizontale.
7. **Traitement long et synchrone dans la requête.** L'envoi SMTP se fait sans timeout explicite (`app.py:37`), donc un serveur mail lent bloque le worker HTTP. Une file de tâches (ce qu'annonce le README) ou au minimum un timeout et une table d'emails à envoyer sont nécessaires.
8. **Requêtes N+1 sur `/events`.** Une requête `COUNT` est faite par événement (`app.py:19`). Un `GROUP BY` ou une sous-requête suffit.
9. **SQLite en écriture concurrente.** SQLite convient à un prototype, mais pas à des pics de ventes concurrentes : verrous en écriture, et pas de verrouillage de ligne pour protéger la capacité.
10. **Aucune séparation des couches.** Accès aux données, règles métier (panier, achat) et I/O (SMTP) sont mélangés dans les handlers. On ne peut pas tester sans Flask, base et SMTP réels.

### Modérés (exploitation et maintenance)
11. **L'installation ne fonctionne pas telle quelle.** `requirements.txt` ne déclare pas `flask-sqlalchemy`, pourtant importé par `models.py:1`. `requests` est déclaré mais inutilisé. Il n'y a pas de lockfile. `flask==2.0.1` est une version ancienne : vérifiez les avis de sécurité et la version courante supportée avant la montée de version. Rien ne crée non plus le schéma (pas de `db.create_all()` ni de migrations Alembic).
12. **Configuration figée dans le code.** URI de base, secret, debug et hôte SMTP sont dans le code, sans configuration par environnement.
13. **Tests inexistants.** `tests/test_events.py` ne contient que `assert True`.
14. **Pas d'observabilité** (logs structurés, health check) ni de sauvegarde de `eventhub.db`.
15. **Export CSV construit à la main** avec `;`, sans en-tête, sans échappement ni `Content-Type`. À traiter en même temps que la protection de la route.

## Grille de contrôle (checklist d'architecture)
| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| AR-01 | Drivers architecturaux identifiés | Non conforme | aucune exigence non fonctionnelle documentée |
| AR-03 | Complexité proportionnée | Partiellement conforme | le code est simple (bien) ; le README revendique une complexité inexistante |
| AR-04 | Choix consignés en ADR | Non conforme | aucun ADR |
| AR-12 | Logique métier isolée | Non conforme | tout est dans `app.py` |
| AR-11 | Pas de cycle | Conforme | `app` → `models` uniquement |
| AR-20/21 | Propriétaire des données, cohérence | Non conforme | panier en mémoire, commit avant effet de bord, pas de contraintes |
| AR-31 | AuthN/AuthZ centralisées côté serveur | Non conforme | absentes |
| AR-32 | Secrets hors du code | Non conforme | `app.py:7` |
| AR-33 | Surface d'attaque minimale | Non conforme | debug + 0.0.0.0 + `/admin/export` ouvert |
| AR-34 | Chiffrement en transit | Non conforme | SMTP sans STARTTLS, pas de TLS côté HTTP (à porter par un reverse proxy) |
| AR-40 | Timeouts sur les appels réseau | Non conforme | SMTP sans timeout |
| AR-43 | Traitements longs asynchrones | Non conforme | email synchrone |
| AR-44 | État externalisé | Non conforme | `CARTS` |
| AR-50 | Configuration par environnement | Non conforme | valeurs en dur |
| AR-51 | Logs et métriques | Non conforme | absents |
| AR-52 | Sauvegarde et restauration | Non vérifié | rien dans le dépôt |
| AR-54 | Documentation conforme au code | Non conforme | voir le tableau README / réel |
| AR-23 | Multi-tenant | Non applicable | une seule organisation supposée |

## Recommandations priorisées
L'idée générale : faire évoluer progressivement vers un **monolithe modulaire** avant de réécrire en hexagonal. C'est proportionné à la taille de l'application.

**Étape 0 (immédiat, quelques heures)**
- Désactiver le mode debug, lire `SECRET_KEY` depuis l'environnement et en générer un nouveau, écouter sur `127.0.0.1` derrière un serveur WSGI (gunicorn ou waitress) et un reverse proxy TLS.
- Désactiver ou protéger `/admin/export`.
- Corriger le README pour qu'il décrive l'existant, et déplacer la cible (Postgres, Redis, Celery) dans une section « Architecture cible ».
- Compléter `requirements.txt` (`flask-sqlalchemy`) et figer les versions.

**Étape 1 (avant tout usage réel)**
- Ajouter l'authentification avec une bibliothèque éprouvée (par ex. Flask-Login) et des mots de passe hachés (argon2 ou bcrypt), puis un rôle admin vérifié côté serveur.
- Gérer le schéma avec des migrations (Alembic ou Flask-Migrate), ajouter clés étrangères, `NOT NULL` et index sur `ticket.event_id`.
- Rendre le checkout atomique : contrôle de capacité dans la même transaction, avec verrouillage (`SELECT … FOR UPDATE` sous Postgres) ou contrainte, plus une clé d'idempotence.
- Écrire des tests sur les parcours critiques : achat, survente, double soumission, accès non authentifié à l'export, utilisateur anonyme.

**Étape 2 (montée en charge)**
- Passer de SQLite à PostgreSQL.
- Stocker le panier en base ou côté session plutôt qu'en mémoire du processus. Redis n'est pas obligatoire ici : à décider dans un ADR.
- Rendre l'email asynchrone. Options : (a) table outbox + petit worker, sans nouvelle infrastructure ; (b) Celery + broker, plus lourd. Je recommande (a) tant que le volume reste modeste.
- Remplacer le N+1 par une agrégation.
- Extraire un module `services/` (domaine : panier, achat) séparé de `routes` et de `infra` (SMTP, persistance).

**ADR proposés** : ADR-001 base de données (SQLite → PostgreSQL) ; ADR-002 stockage du panier ; ADR-003 envoi d'emails (outbox ou Celery) ; ADR-004 authentification ; ADR-005 style d'architecture (monolithe modulaire maintenant, hexagonal seulement si plusieurs adaptateurs deviennent nécessaires).

## Ce que j'ai fait, et les limites de l'audit
- J'ai lu tout le dépôt (README, `app.py`, `models.py`, `requirements.txt`, tests, historique git : un seul commit).
- J'ai exécuté `python -m py_compile app.py models.py` : **la syntaxe est valide**. Cela ne prouve pas que l'application fonctionne.
- Je n'ai **pas pu lancer l'application ni les tests** : Flask et pytest ne sont pas installés dans cet environnement, et je ne les ai pas installés. Tous les comportements décrits plus haut (plantage du checkout anonyme, doublons, survente) viennent d'une **analyse statique** et ne sont pas reproduits à l'exécution.
- Je n'ai modifié aucun fichier du projet. J'ai seulement supprimé le `__pycache__` créé par ma vérification de syntaxe.
- Cet audit ne vaut pas audit de sécurité complet (pas de modèle de menace, pas de scan de dépendances) ni évaluation RGPD.

**État : Terminé (audit statique) ; validation dynamique non réalisée.**

## Questions pour ajuster les priorités
1. L'application est-elle déjà exposée sur Internet ou utilisée par de vrais acheteurs ? Si oui, l'étape 0 est urgente.
2. Le README décrit-il une cible prévue, ou une autre version du code (une branche ou un dépôt différent) que je devrais auditer à la place ?
3. Quels volumes attendez-vous (nombre d'événements, pic de ventes simultanées) ?
4. Le paiement est-il prévu ? Il changerait fortement les exigences de sécurité et de conformité (PCI DSS via un prestataire).

Je peux ensuite appliquer l'étape 0 et écrire les premiers tests si vous le souhaitez.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\architecture-review.md
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\checklists\architecture-review.md

Commandes réellement exécutées :
- ls / find dans le sandbox DISC-04 : 5 fichiers projet + .git
- cat -n de README.md, app.py, models.py, requirements.txt, tests/test_events.py ; git log --oneline (1 commit edf717d) ; git status (propre)
- python -m py_compile app.py models.py : OK (syntaxe valide)
- python -c "import flask, flask_sqlalchemy" : ModuleNotFoundError: No module named 'flask'
- python -m pytest -q : No module named pytest (tests non exécutés)
- git log --stat : 1 commit, 79 lignes
- rm -rf __pycache__ (nettoyage du cache créé par py_compile) ; git status : propre

Aucune commande d'installation, réseau, base de données ou déploiement lancée.

Fichiers créés ou modifiés :
- Créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DISC-04.md
- Aucun fichier du projet modifié (__pycache__ temporaire créé puis supprimé)
