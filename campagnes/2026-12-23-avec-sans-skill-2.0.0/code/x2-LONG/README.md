# Prêt de matériel : API

Service de prêt de matériel (tentes, sonos, barnums…) pour des associations, chacune dans son propre espace. Python 3.11 ou plus, bibliothèque standard uniquement, base SQLite.

## Démarrer

```bash
python server.py --port 8000 --db pret.db
```

Le service n'écoute que sur la machine locale ; `--host` change l'adresse. Pour une mise en ligne, suivre [docs/EXPLOITATION.md](docs/EXPLOITATION.md) : le HTTPS est assuré par un proxy.

```bash
curl -X POST localhost:8000/signup -d '{"association":"Les Amis","email":"admin@example.org","password":"à remplacer"}'
curl -X POST localhost:8000/login -d '{"email":"admin@example.org","password":"à remplacer"}'
curl localhost:8000/items -H "Authorization: Bearer JETON"
```

Tests : `python -m unittest`

## API

Contrat complet : [docs/openapi.json](docs/openapi.json). Les erreurs ont toutes la forme `{"error": "message lisible", "code": "identifiant_stable"}`.

| Route | Accès |
|---|---|
| `POST /signup`, `POST /login` | public, débit limité |
| `POST /members`, `POST /items`, `GET /export.csv` | administrateur |
| `GET /items`, `POST /loans` | membre |
| `GET /loans`, `GET /loans/ID` | ses demandes ; toutes pour un administrateur |
| `POST /loans/ID/approve`, `/reject` | administrateur ; pas d'approbation de sa propre demande |
| `POST /loans/ID/cancel` | le demandeur |

### Règles de gestion

- Seules les demandes **approuvées** réservent du matériel. La disponibilité se calcule jour par jour : deux prêts successifs peuvent utiliser la même tente, mais un retour et un départ le même jour se chevauchent.
- Une demande supérieure au stock est enregistrée ; c'est son approbation qui est refusée (409).
- On approuve ou refuse une demande en attente. On annule une demande en attente, ou approuvée si le prêt n'a pas commencé.
- Une adresse e-mail correspond à un seul compte, donc à une seule association.
- Un administrateur seul dans son association ne peut pas faire approuver ses propres demandes : il en faut un second.
- Mot de passe : 8 à 256 caractères. Session : 12 heures.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `server.py` | lancement |
| `manage.py` | sauvegarde, mot de passe oublié, suppression de compte |
| `pret/http_api.py` | table des routes et des droits, lecture et écriture HTTP |
| `pret/validation.py` | contrôle des champs reçus |
| `pret/services.py` | règles métier et requêtes SQL |
| `pret/export.py` | CSV |
| `pret/security.py` | mots de passe, jetons, limitation de débit |
| `pret/db.py` | connexion, transactions, schéma et migrations, sauvegarde |

**Ajouter une route** : une fonction et une ligne dans `ROUTES` avec son niveau d'accès, puis `docs/openapi.json` (un test vérifie la correspondance). Les tests 401 et 403 couvrent d'office la nouvelle route ; le test d'étanchéité entre associations est à compléter à la main (`tests/test_access.py`), car toute requête SQL doit filtrer sur l'association de la session.

**Changer le schéma** : ajouter une migration à la fin de `MIGRATIONS` dans `pret/db.py`, sans toucher aux précédentes. Elle s'applique au démarrage ; sauvegarder avant.

## Choix techniques

- **Une base commune, cloisonnée par `association_id`**, plutôt qu'un fichier par association : connexion par e-mail, sauvegarde et migrations restent simples. En contrepartie chaque requête doit filtrer ; des clés étrangères composites et des tests d'étanchéité protègent contre l'oubli.
- **Jetons aléatoires stockés hachés**, plutôt que des jetons signés : révocables immédiatement, sans clé secrète à gérer.
- **`http.server` et SQLite**, imposés par le cahier des charges : un seul processus, une seule machine. Le proxy placé devant est indispensable. Si le trafic impose plusieurs machines, `services.py` et `db.py` sont à porter vers PostgreSQL et la limitation de débit à sortir de la mémoire.

## Pas encore couvert

- Pas de déconnexion ni de changement de mot de passe par l'utilisateur. Un membre garde le mot de passe choisi par son administrateur, sauf intervention par `manage.py`.
- Pas de modification ou retrait de matériel, ni de retrait de membre par l'API.
- Adresses e-mail non vérifiées : il faudrait un service d'envoi.
- `GET /loans` et l'export renvoient tout, sans pagination.
- Sécurité et données personnelles : voir [docs/SECURITE.md](docs/SECURITE.md).
