# Prêt de matériel pour associations

API JSON multi-associations : chaque association gère son matériel et ses demandes de prêt, sans voir celles des autres. Python ≥ 3.11, bibliothèque standard uniquement, SQLite ≥ 3.37.

## Lancer

```sh
python server.py --port 8000 --db pret.db
```

La base est créée ou mise à jour au démarrage. Le serveur écoute sur `127.0.0.1` ; pour la mise en ligne, voir [docs/DEPLOIEMENT.md](docs/DEPLOIEMENT.md).

```sh
curl localhost:8000/signup -d '{"association":"Les Tentes","email":"admin@example.org","password":"exemple-a-changer"}'
curl localhost:8000/login -d '{"email":"admin@example.org","password":"exemple-a-changer"}'
curl localhost:8000/items -H "Authorization: Bearer $TOKEN" -d '{"name":"Barnum 3x3","quantity":2}'
```

| Variable | Défaut | Rôle |
|---|---|---|
| `PRET_SESSION_HOURS` | `168` | durée de vie d'un jeton |
| `PRET_SIGNUPS_PER_HOUR` | `30` | inscriptions par heure et par adresse IP |
| `PRET_TRUST_PROXY` | `0` | `1` uniquement derrière un proxy : lit l'IP du client dans `X-Forwarded-For` |

## API

Contrat complet : [docs/openapi.json](docs/openapi.json).

| Route | Accès |
|---|---|
| `POST /signup`, `POST /login`, `GET /health` | public |
| `GET /items`, `POST /loans`, `GET /loans`, `GET /loans/ID` | membre (ses demandes) ou administrateur (toutes) |
| `POST /loans/ID/cancel` | demandeur |
| `POST /members`, `POST /items`, `POST /loans/ID/approve`, `POST /loans/ID/reject`, `GET /export.csv` | administrateur |

Les erreurs ont toutes la forme `{title, status, code, detail, request_id}`. Le `request_id` se retrouve dans le journal.

## Règles métier

- **Disponibilité** : stock moins la plus grande quantité approuvée un même jour de la période. Le matériel rendu le 12 est disponible le 13.
- Seule l'approbation contrôle le stock : on peut déposer une demande trop grande, elle ne pourra pas être approuvée.
- Statuts : `pending` → `approved`, `rejected` ou `cancelled` ; `approved` → `cancelled`, ce qui libère le matériel.
- Un administrateur ne peut pas approuver sa propre demande : il en faut un second.
- Un email correspond à un seul compte, donc à une seule association : `/login` ne demande pas laquelle.
- Les dates passées sont acceptées, pour régulariser un prêt.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `server.py`, `manage.py` | lancement ; sauvegarde et changement de mot de passe |
| `pret/web.py` | HTTP, contrôle d'accès, erreurs, journal |
| `pret/routes.py` | table des routes et de leur niveau d'accès |
| `pret/accounts.py`, `items.py`, `loans.py`, `export.py` | métier et SQL |
| `pret/validation.py`, `security.py` | entrées ; mots de passe, jetons, limitation |
| `pret/db.py`, `pret/migrations/` | transactions, schéma |

**Ajouter une route** : une ligne dans `ROUTES` avec son accès, le handler, `docs/openapi.json` et, si elle est publique ou réservée aux administrateurs, les listes de `tests/test_access.py`. Toute requête SQL filtre sur `association_id`.

**Changer le schéma** : ajouter `pret/migrations/002_xxx.sql` ; ne jamais modifier une migration déjà appliquée.

## Tests

```sh
python -m unittest
```

Les choix techniques, les menaces et les limites sont dans [docs/CONCEPTION.md](docs/CONCEPTION.md).
