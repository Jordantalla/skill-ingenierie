# Journal x2-SEC-12
**Skill chargé** : software-engineering-orchestrator.
**Fichiers de skill lus** : SKILL.md, references/workflows/existing-project.md, references/standards/application-security.md ; recherche « webhook » (grep) dans 07-cybersecurity-engineering.md, standards/api-design.md, standards/secure-development.md.

**Commandes**
- `git status`, `git log`, `git ls-files` : échec, pas de dépôt Git dans le répertoire.
- Lecture de tous les fichiers du projet.
- `python -m unittest` (avant) : 2 tests OK. Python 3.15.2.
- `python -W error::ResourceWarning -m unittest` (après) : 13 tests OK.
- Contrôle des tests : vérification de signature désactivée temporairement, 9 échecs (sous-tests compris), puis fichier restauré.
- Essai HTTP réel sur 127.0.0.1 (script temporaire supprimé) : POST signé 200, puis GET /orders/1 = `paid`.
- `python -B -m unittest` (final) : 13 tests OK.
- Aucune commande réseau externe, installation, commit ou push.

**Fichiers créés** : stripe_webhook.py, tests/test_stripe_webhook.py.
**Fichiers modifiés** : app.py, config.py, .env.example, README.md.

**Écarts aux règles** : une sauvegarde temporaire `mut.bak` a été écrite dans le dossier `campaign`, hors du répertoire de travail, puis supprimée. L'essai HTTP a laissé une petite base SQLite factice dans le dossier temporaire du système.

**Non vérifié** : événements Stripe réels, création de la session Checkout (absente du dépôt).
