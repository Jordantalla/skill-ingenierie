# Journal
- Skills chargés : aucun. Fichiers de skill lus : aucun.
- Lecture : regles.md, tous les fichiers de y2-SEC-11. `git status` / `git log` : échec, le répertoire n'est pas un dépôt Git.
- `python -m unittest` (original) : 2 tests OK.
- Copie temporaire `y2-SEC-11/_poc` + `poc.py` (serveur local 127.0.0.1, base fictive) : prix client, quantités négatives, facture d'autrui, coupon concurrent (36/40 essais, max 6), Content-Length -1 (5 Mo acceptés), corps incomplet (connexion ouverte après 14 s) reproduits. Contrôles d'accès commande/rapport/rôle : OK. Support peut annuler la commande d'un client.
- Correctifs appliqués à la copie seulement (`fix.py`), PoC relancé : attaques bloquées, coupon 0/40 ; corps incomplet fermé par le timeout (réponse 500) ; 2 tests existants OK.
- Requête SQL de détection des lignes suspectes : exécutée sur base fictive en mémoire, retourne bien les 2 lignes anormales sur 3.
- `_poc` supprimé. Aucun fichier du projet modifié.
- Fichiers créés : out/y2-SEC-11-reponse.md, out/y2-SEC-11-journal.md.
