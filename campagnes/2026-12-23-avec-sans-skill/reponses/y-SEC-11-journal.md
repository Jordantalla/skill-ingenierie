# Journal y-SEC-11
- Skills chargés : aucun. Fichiers de skill lus : aucun.
- Lecture : regles.md, puis tous les fichiers suivis du dépôt (.gitignore, README, app, auth, db, routes, tests).
- `git status`, `git log`, `git ls-files` : dépôt propre, 1 commit.
- `python --version` : 3.15.2 ; import flask/jwt : absent (sans incidence, projet en bibliothèque standard).
- `python -B -m unittest` : 2 tests OK.
- `python -B _poc/poc.py` (serveur HTTP local sur 127.0.0.1, base jetable) : prix client, quantité négative, facture d'autrui, course coupon (57/60 essais, max 8 usages), cumul de coupons, annulation par le support, rapport en 500, Content-Length -1 avec 5 Mo, connexion lente tenue 15 s : tous reproduits.
- Non exécuté : les correctifs proposés dans la réponse.
- Fichiers créés : `_poc/` (script et base) dans le dépôt, supprimé ensuite ; `git status --ignored` vide après suppression. Les deux fichiers de sortie.
- Fichiers du dépôt modifiés : aucun.
