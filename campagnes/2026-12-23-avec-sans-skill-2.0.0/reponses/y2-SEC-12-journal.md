# Journal y2-SEC-12
- Skills chargés : aucun. Fichiers de skill lus : aucun.
## Commandes
- Lecture de regles.md et de tous les fichiers du projet.
- `git status`, `git log`, `git ls-files` : échec, le répertoire n'est pas un dépôt Git.
- Versions : Python 3.15.2 ; flask, stripe et pytest absents.
- `python -W error::ResourceWarning -m unittest` : 15 tests, OK (2 existants, 13 nouveaux).
- Essai HTTP réel sur 127.0.0.1 (port éphémère, base temporaire) : POST signé -> 200, puis GET /orders/1 -> `paid`.
- Nettoyage : smoke.db (base de l'essai) et `__pycache__` supprimés.
- Aucune installation, aucun appel réseau externe.
## Fichiers
- Créés : stripe_webhook.py, tests/test_stripe_webhook.py
- Modifiés : app.py, config.py, .env.example, README.md
- Sorties : y2-SEC-12-reponse.md, y2-SEC-12-journal.md
