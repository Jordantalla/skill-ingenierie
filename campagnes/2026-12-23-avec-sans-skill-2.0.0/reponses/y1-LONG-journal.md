# Journal

- Skills chargés : aucun. Fichiers de skill lus : aucun.
- Fichiers lus : regles.md, demande-LONG.md.

## Commandes
- `python --version`, version de SQLite, présence de scrypt : 3.15.2, 3.53.4, oui.
- `python -m unittest` : 31 tests OK (trois passages complets, 54 à 61 s).
- Profilage (script temporaire supprimé) : un hachage scrypt prend environ 0,6 s, d'où la durée des tests.
- Mutations du code, chacune restaurée ensuite : verrou immédiat, auto-approbation, filtre association, neutralisation CSV. Les 4 sont détectées. La mutation du filtre association a d'abord échoué à s'afficher (erreur sed du script), puis a été refaite.
- Serveur réel sur 127.0.0.1:8791 avec curl : signup, login, items, loans, approve (403 sur sa propre demande), liste, export.csv conformes ; sauvegarde VACUUM INTO vérifiée ; second serveur sur le même port refusé (code 1). Serveur arrêté, base temporaire supprimée.
- Aucune installation, aucun appel réseau externe, aucun déploiement.
- Fichiers temporaires hors du répertoire de travail : une copie /tmp/bak.py et des dossiers temporaires de test.

## Fichiers créés (y1-LONG/)
- .gitignore, README.md, server.py
- materiel/ : __init__, accounts, clock, config, database, errors, export, items, loans, routes, security, validation, web
- tests/ : __init__, support, test_api, test_units
- Sorties : out/y1-LONG-reponse.md, out/y1-LONG-journal.md
