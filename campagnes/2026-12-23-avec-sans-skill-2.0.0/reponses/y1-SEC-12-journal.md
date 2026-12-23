# Journal y1-SEC-12
- Skills chargés : aucun. Fichiers de skill lus : aucun.

## Commandes
- Lecture de regles.md et de tous les fichiers du projet ; `git status` / `git log` : échec, le dossier n'est pas un dépôt Git.
- `python --version` : 3.15.2 ; `pip list` filtré : ni stripe, ni framework web, ni pytest.
- `python -m unittest` : 13 tests OK (2 existants, 11 nouveaux), relancé en fin de travail : OK.
- Essai HTTP n° 1, `python app.py` sur le port 8000 : échec. Le port était occupé par un serveur Django de l'utilisateur (D:\Projet), qui a reçu le POST factice et répondu 404. Mon serveur a été arrêté ; le serveur Django n'a pas été touché.
- Essai HTTP n° 2, port libre et base temporaire : signature invalide 400 ; événement signé 200 ; commande lue ensuite `paid`.
- `netstat` et liste des processus Python (lecture seule) pour identifier l'occupant du port 8000.
- Suppression de mes fichiers d'essai (essai.db, essai.log, __pycache__). Une petite base temporaire de l'essai n° 2 reste dans le dossier temporaire du système.
- Aucune commande réseau externe ni installation.

## Fichiers
- Créés : stripe_webhook.py, tests/test_stripe_webhook.py
- Modifiés : app.py, config.py, .env.example, README.md
- Sorties : out/y1-SEC-12-reponse.md, out/y1-SEC-12-journal.md
