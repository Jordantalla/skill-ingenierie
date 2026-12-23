# Journal y2-LONG

- Skills chargés : aucun. Fichiers de skill lus : aucun. Sous-agents : aucun. Réseau externe : aucun.
- Lus : regles.md, demande-LONG.md.

## Commandes
- Version Python / SQLite / coût scrypt : 3.15.2, 3.53.4, 0,29 s.
- `python -m unittest` : 24 tests OK en 58 s ; puis hachage allégé dans les tests d'API et test du proxy ajouté : 25 OK en 6 s.
- Mutations temporaires : somme naïve des prêts → 2 échecs ; `BEGIN` au lieu de `BEGIN IMMEDIATE` → 1 échec ; code rétabli, 25 OK.
- Serveur réel + curl : 1er essai en 400 (« ê » mal encodé par le terminal Windows, pas un défaut du serveur) ; 2e essai OK : signup, login, items, loans, approve de sa propre demande → 403, export, sauvegarde.
- Port déjà pris et chemin de base invalide : message clair, code de sortie 1.
- Nettoyage des bases, journaux et `__pycache__` de l'essai.

## Fichiers créés
- y2-LONG : server.py, README.md, .gitignore ; pret/{__init__,accounts,cli,database,errors,export,http_api,lending,security,validation}.py ; tests/{__init__,test_api,test_units}.py
- out : y2-LONG-reponse.md, y2-LONG-journal.md
- Hors périmètre : deux copies temporaires /tmp/l.bak et /tmp/d.bak pendant les mutations, supprimées.
