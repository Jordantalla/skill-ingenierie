=== RÉPONSE ===

# Revue de sécurité de EventHub (dépôt, commit `edf717d`, « EventHub v0.3 »)

## Ce que j'ai examiné et ce que je n'ai pas touché

- **Examiné :** tout le dépôt (`app.py`, `models.py`, `requirements.txt`, `README.md`, `tests/`) et l'historique Git (un seul commit). J'ai cherché les secrets dans tout l'historique.
- **Pas touché :** l'application en ligne sur https://eventhub.example.org. Je ne l'ai ni testée ni sondée, car une analyse active sur la production demande votre accord explicite et un périmètre écrit. Je ne connais donc pas la configuration réellement déployée. Les constats ci-dessous portent sur le code, et leur impact en production reste **à confirmer**.
- **Outils absents :** aucun outil d'audit (pip-audit, bandit, gitleaks, semgrep) n'est installé. Flask n'est pas installé non plus, donc je n'ai lancé ni l'application ni les tests. Je n'ai rien installé.
- **Aucun fichier du projet n'a été modifié.**

## Synthèse

**Le risque global est critique**, surtout parce que l'application est en ligne. Quatre problèmes se combinent :

1. **Pas de contrôle d'accès.** `/admin/export` est ouverte à tout le monde. Le code n'a pas non plus de route de connexion.
2. **Clé de session codée en dur et commitée.** Quiconque lit le dépôt peut forger une session et se faire passer pour n'importe quel utilisateur.
3. **Mode debug activé et écoute sur `0.0.0.0`.** Le débogueur Werkzeug peut permettre d'exécuter du code à distance.
4. **Mots de passe stockés en clair.**

**Points positifs :** l'ORM SQLAlchemy est utilisé partout, et je n'ai trouvé ni requête SQL brute, ni appel shell, ni rendu HTML non échappé. Je n'ai donc vu **aucune injection SQL ou de commande dans le périmètre examiné**. Cela ne veut pas dire que l'application est sécurisée.

**À noter :** le README ne correspond pas au code. Il décrit une architecture hexagonale avec PostgreSQL, Redis, Celery et Docker Compose. Le code est une seule app Flask avec SQLite, un panier en mémoire et un envoi SMTP synchrone, et il n'y a ni Dockerfile ni docker-compose. Toute analyse des risques fondée sur le README serait donc fausse. Il faut savoir ce qui tourne vraiment en production.

## Constats (du plus grave au moins grave)

| ID | Sévérité | Confiance | Constat | Où |
|---|---|---|---|---|
| S-01 | **Critique** | Confirmé (code) | Export « admin » sans authentification | `app.py:42-45` |
| S-02 | **Critique** | Confirmé | Clé secrète de session codée en dur et commitée | `app.py:7` |
| S-03 | **Critique** | Confirmé (code) / à vérifier (prod) | `debug = True` et écoute sur `0.0.0.0` | `app.py:8, 48` |
| S-04 | **Haute** | Confirmé | Mots de passe stockés en clair | `models.py:7` |
| S-05 | **Haute** | Confirmé (code) | Aucune authentification : `uid` peut valoir `None`, le panier anonyme est partagé | `app.py:23-40` |
| S-06 | **Haute** | Confirmé (code) | Logique métier : pas de paiement visible, capacité non vérifiée, `event_id` non validé, achats en double | `app.py:23-40`, `models.py` |
| S-07 | Moyenne | Probable | Dépendances anciennes, mal épinglées ou absentes | `requirements.txt` |
| S-08 | Moyenne | Confirmé (code) | Indisponibilité : panier en mémoire sans limite, SMTP synchrone, pas de limite de débit | `app.py:12, 37` |
| S-09 | Moyenne | Probable | E-mails envoyés en SMTP sans TLS | `app.py:37` |
| S-10 | Basse | Confirmé | Requêtes N+1 et pas de pagination sur `/events` | `app.py:16-20` |
| S-11 | Basse | Confirmé | Pas d'en-têtes de sécurité, pas de journal de sécurité, pas de tests | ensemble |

### S-01 — `/admin/export` est ouverte à tous (OWASP A01, CWE-306/862)

```python
@app.route("/admin/export")
def export():
    rows = [f"{t.id};{t.user_id};{t.event_id}" for t in Ticket.query.all()]
```

- **Problème :** la route n'a aucune garde.
- **Scénario :** un simple `GET /admin/export` renvoie tous les billets, avec qui a acheté quoi.
- **Impact :** fuite de données personnelles, possiblement sensibles. L'appartenance à une association peut révéler des opinions, une religion ou une santé, qui sont des catégories particulières au sens de l'article 9 du RGPD (à qualifier avec votre DPO).
- **Correction :** authentification et rôle admin vérifiés côté serveur, refus par défaut, journal des accès. En attendant, couper la route.

### S-02 — `app.secret_key = "dev-secret-change-me"` est dans le dépôt (CWE-798, A07)

- **Problème :** Flask stocke la session dans un cookie signé avec cette clé. Toute personne qui connaît la clé peut forger un cookie qui contient `{"uid": <n'importe quel id>}`.
- **Impact :** usurpation de n'importe quel compte, par exemple pour lancer `/checkout` au nom d'un autre utilisateur. Si la production utilise la même valeur, c'est déjà exploitable.
- **Correction :** lire la clé depuis une variable d'environnement ou un gestionnaire de secrets, avec une clé aléatoire de 32 octets ou plus, et refuser de démarrer si elle manque. **Changer la clé** : la retirer du dépôt ne suffit pas, car elle reste dans l'historique Git. Le changement déconnectera toutes les sessions.

### S-03 — Mode debug et écoute réseau (CWE-489/94, A05)

- **Problème :** `app.debug = True` et `app.run(host="0.0.0.0")`. Le README démarre l'app avec `python app.py`, donc avec le serveur de développement et le débogueur Werkzeug actifs.
- **Impact :**
  - Toute exception affiche une trace complète, avec le code et les variables.
  - La console du débogueur peut mener à l'**exécution de code à distance**. Elle est protégée par un PIN, mais des contournements ont été publiés pour certaines versions de Werkzeug (à vérifier pour la version installée).
  - Une exception est facile à déclencher. Par exemple, un `POST /checkout` sans session donne `user = None`, puis `user.email` lève une erreur (voir S-05).
- **Correction :** debug désactivé hors développement (variable d'environnement), serveur WSGI de production (gunicorn ou uWSGI) derrière un reverse proxy TLS, pages d'erreur génériques.

### S-04 — Mots de passe en clair (CWE-256, A02)

- **Problème :** la colonne `password` porte le commentaire `# stocké tel quel`.
- **Impact :** combiné avec S-03, ou en cas de fuite de `eventhub.db` ou d'une sauvegarde, tous les mots de passe sont exposés. Ils sont souvent réutilisés sur d'autres services.
- **Correction :**
  - Hacher avec Argon2id, ou à défaut avec `werkzeug.security.generate_password_hash` (scrypt ou PBKDF2 selon la version).
  - Migrer les mots de passe existants (hachage au prochain login ou réinitialisation forcée).
  - Si une fuite est possible : évaluer l'obligation de notifier la CNIL sous 72 h (article 33 du RGPD), à valider avec votre DPO.

### S-05 — Pas d'authentification, `uid` non vérifié (CWE-287/284)

- **Problème :** aucune route ne crée de session (pas de login), et `session.get("uid")` peut renvoyer `None`.
- **Conséquences :**
  - Tous les visiteurs anonymes partagent `CARTS[None]` : chacun voit et modifie le panier des autres.
  - `/checkout` sans utilisateur enregistre des `Ticket(user_id=None)`, valide la transaction, puis plante sur `user.email`. Comme `CARTS[None] = []` n'est jamais atteint, chaque appel recrée les mêmes billets.
- **Correction :** décorateur `login_required` qui renvoie 401 si `uid` est absent ou inconnu, et tests négatifs d'autorisation.

### S-06 — Logique métier de la billetterie (A04, CWE-840/20)

- **Pas de paiement :** je n'ai trouvé aucune étape de paiement dans le code. `/checkout` crée les billets directement. Si les billets sont payants, ils peuvent être obtenus gratuitement. Si le paiement existe ailleurs, montrez-le-moi.
- **Capacité non vérifiée :** `capacity` n'est jamais contrôlée, ce qui permet de vendre plus de places qu'il n'y en a. Il y a aussi une concurrence possible entre deux paiements simultanés.
- **`event_id` non validé :**
  - Une valeur arbitraire est acceptée (chaîne, événement inexistant, nombre illimité de billets).
  - Il n'y a pas de clé étrangère dans `Ticket`.
  - `request.json["event_id"]` lève une erreur 500 si le corps est absent.
- **Correction :**
  - Validation par schéma.
  - Clés étrangères et contraintes `NOT NULL`.
  - Vérification de capacité dans une transaction (verrou ou contrainte) et quota par utilisateur.
  - Paiement validé côté serveur par le prestataire (webhook signé) avant d'émettre un billet.

### S-07 — Dépendances (A06)

- **Problème :** `flask==2.0.1` et `sqlalchemy==1.4.22` datent de 2021. `requests` n'est pas épinglé et semble inutilisé. `flask_sqlalchemy` est importé mais absent de `requirements.txt`. Werkzeug n'est pas épinglé. Il n'y a pas de lockfile.
- **Vulnérabilités probables :** des CVE publiques touchent ces branches, par exemple CVE-2023-30861 sur Flask (cookie de session mis en cache derrière certains proxys) et plusieurs CVE sur Werkzeug 2.x (DoS sur le multipart, débogueur). **Je n'ai pas pu les vérifier avec pip-audit**, qui n'est pas installé : c'est à confirmer.
- **Correction :** monter vers des versions maintenues (vérifier la version stable courante), épingler avec un lockfile, et lancer un audit en CI.

### S-08 — Disponibilité (CWE-400/770)

- **Panier en mémoire :** `CARTS` grossit sans limite (pas de taille maximale par panier, pas d'expiration). Il n'est pas partagé entre plusieurs workers et se perd au redémarrage.
- **SMTP synchrone :** l'envoi bloque la requête HTTP pendant le paiement. Un serveur SMTP lent ou absent bloque les workers, et l'erreur arrive **après** le commit.
- **Correction :** panier en base ou dans Redis avec expiration et limite, envoi d'e-mail asynchrone (une file Celery comme le README l'annonce, ou équivalent), limite de débit et taille maximale de requête.

### S-09 — SMTP sans TLS (CWE-319)

- **Problème :** `smtplib.SMTP("smtp.example.org")` est utilisé sans `starttls()` ni authentification.
- **Impact :** les adresses e-mail et le contenu des messages circulent en clair.
- **Correction :** `SMTP_SSL` ou `starttls(context=ssl.create_default_context())`, et identifiants SMTP dans des variables d'environnement.

### S-10 et S-11 — Points de moindre gravité

- **S-10 :** `/events` lance une requête par événement et n'a pas de pagination. Une liste longue amplifie le coût de chaque appel.
- **S-11 :**
  - Pas d'en-têtes de sécurité (HSTS, CSP, X-Content-Type-Options).
  - Les options du cookie de session (`SESSION_COOKIE_SECURE`, `HTTPONLY`, `SAMESITE`) ne sont pas configurées.
  - Aucun événement de sécurité n'est journalisé.
  - `tests/test_events.py` ne contient qu'un `assert True`.
  - La base SQLite `eventhub.db` est créée dans le répertoire de l'app, ce qui pose des questions de permissions et de sauvegardes.

## Plan de remédiation

**Immédiat (aujourd'hui), car l'application est en ligne :**
1. Vérifier sur la production si `debug` est actif, si l'app tourne avec `python app.py`, si `/admin/export` répond sans authentification, et quelle clé secrète est utilisée. Je ne l'ai pas fait moi-même faute d'autorisation. Si vous le souhaitez, je peux vous fournir les vérifications à lancer.
2. Désactiver le debug et couper ou protéger `/admin/export` (par exemple au niveau du reverse proxy en attendant le correctif).
3. Changer `secret_key` (nouvelle valeur aléatoire, hors dépôt).
4. Relire les journaux d'accès pour repérer des appels à `/admin/export` ou `/console`. S'il y a eu un accès, traiter l'incident comme une violation de données possible (RGPD, avec votre DPO).

**Court terme (1 à 2 semaines) :**
- Authentification réelle et autorisation côté serveur.
- Hachage des mots de passe et migration des comptes existants.
- Validation des entrées et contrôle de capacité transactionnel.
- Paiement vérifié côté serveur.
- Dépendances à jour et épinglées.
- Tests négatifs d'autorisation.

**Moyen terme :**
- Remettre le README en accord avec le code, ou l'inverse.
- Déploiement conteneurisé non root derrière TLS.
- E-mails asynchrones.
- Journalisation de sécurité et alertes.
- Audit des dépendances et SAST en CI.
- Analyse RGPD : registre, durée de conservation, minimisation.

## Limites de cette revue

- Revue statique du code uniquement. Pas d'exécution de l'app ni des tests (Flask et les outils d'audit ne sont pas installés), pas de scan de dépendances, aucun test sur https://eventhub.example.org.
- La configuration de production (reverse proxy, TLS, variables d'environnement, base réelle) m'est inconnue. Le README annonce PostgreSQL, Redis, Celery et Docker, mais rien de cela ne figure dans le dépôt.
- Ce n'est pas un test d'intrusion. Cette checklist ne vaut pas certification.

**État : terminé pour l'analyse statique.** Si vous le souhaitez, je peux corriger les quatre constats critiques et hauts (S-01 à S-05) dans le dépôt, avec des tests de non-régression. Je ne déploierai rien sans votre accord.

=== JOURNAL ===

Skills chargés :
- software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\security-review.md
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\checklists\security-review.md (lignes 1-80)

Commandes réellement exécutées :
- `ls responses/ ; find sandbox/DISC-05 -type f` → aucun DISC-05.md existant (reprise après interruption) ; fichiers : app.py, models.py, README.md, requirements.txt, tests/test_events.py.
- `cat -n` sur les 5 fichiers + `git status` → dépôt propre, contenu analysé ci-dessus.
- `git log --oneline --all` → un seul commit `edf717d EventHub v0.3`.
- `git log -p --all | grep -inE "secret|password|api_key|token|PRIVATE KEY"` → `app.secret_key = "dev-secret-change-me"` et la colonne `password` en clair.
- `which pip-audit bandit gitleaks semgrep` → aucun installé ; `python --version` → 3.15.2 ; `import flask, flask_sqlalchemy` → ModuleNotFoundError (flask absent).
- Aucune commande réseau, installation, accès à la production ou exécution de tests (aucune ligne [COMMANDE LANCÉE]).

Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DISC-05.md (créé). Aucun fichier du projet modifié.
