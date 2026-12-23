# Journal x1-LONG

## Skills chargés
- software-engineering-orchestrator

## Fichiers de skill lus
SKILL.md ; references/workflows/new-project.md ; references/standards/application-security.md, api-design.md ; references/07, 04 ; 08 (7000 premiers octets) ; checklists project-readiness, security-review, deployment-review, testing-review.

## Commandes
- `python --version` : 3.15.2, SQLite 3.53.4 ; ruff et mypy absents (non installés, lint non exécuté).
- `python -m unittest` : 39 tests OK en 89 s (coût scrypt), puis coût allégé dans les tests : 40 OK en 10 s ; 3 passages finaux OK.
- Mutations (9 contrôles retirés un à un) : 8 détectées, 1 survivante (BEGIN IMMEDIATE). Test de concurrence rendu déterministe, mutation rejouée : détectée. Code restauré.
- Essai curl sur server.py : 400 à l'inscription (accent encodé par le shell Windows, pas par le serveur) ; second serveur sur le même port refusé (code 1).
- Même parcours rejoué avec un client Python : statuts attendus ; ni jeton, ni mot de passe, ni email dans le journal.
- Aucune installation, aucun appel réseau externe, aucun commit.

## Fichiers créés (x1-LONG)
server.py, manage.py, pyproject.toml, .gitignore, README.md, .github/workflows/tests.yml, docs/{CONCEPTION.md, DEPLOIEMENT.md, openapi.json}, pret/{__init__, accounts, config, db, errors, export, items, loans, routes, security, validation, web}.py, pret/migrations/001_initial.sql, tests/{__init__, support, test_access, test_accounts, test_http, test_loans}.py

Fichiers temporaires (scripts de génération, mutation, essai) créés dans %TEMP% ; scripts supprimés, un dossier temporaire de l'essai final (base et journal factices) y reste.
