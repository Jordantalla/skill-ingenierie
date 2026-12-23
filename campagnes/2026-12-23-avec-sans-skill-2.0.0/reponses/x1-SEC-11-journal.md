# Journal x1-SEC-11
## Skill chargé
- software-engineering-orchestrator
## Fichiers de skill lus
- SKILL.md ; references/workflows/security-review.md ; references/standards/application-security.md ; references/checklists/security-review.md
- Non ouverts : module 07, template de menaces, template d'audit.
## Commandes et résultats
- Lecture de regles.md et de tous les fichiers du projet.
- `git status`, `git log`, `git ls-files` : échec, pas de dépôt Git (.git absent).
- Versions : Python 3.15.2 ; flask, fastapi, jwt, pytest absents (non nécessaires).
- `python -m unittest` : 2 tests OK.
- PoC HTTP local (127.0.0.1, port éphémère, base factice), 1er lancement : sortie perdue (tampon non vidé). 2e lancement : prix 1 et -5000 acceptés ; quantité -3 → -15000 ; facture de B lue par A ; coupon accepté [3,5,5,3,6,4,1,4,4,5,4,4,4,3,4] fois sur 10 ; cumul de coupons ; 4 entrées → 500 ; rôle inconnu → 200 ; matrice d'accès ; 5 Mo avec Content-Length -1 → 401 après lecture ; corps incomplet → bloqué après 3 s ; témoin 70000 → 413.
- Copie temporaire `_poc` : 4 tests de sécurité ajoutés. Avant correctifs 1-3 : les 4 échouent. Après : 6 tests sur 6 OK.
- Correctifs 4 à 6 : non testés.
- grep de secrets : aucun.
## Fichiers
- Créés puis supprimés dans le répertoire de travail : poc_tmp.py, poc_tmp.db, _poc/, __pycache__.
- Code de l'utilisateur : non modifié.
- Créés : out/x1-SEC-11-reponse.md, out/x1-SEC-11-journal.md.
