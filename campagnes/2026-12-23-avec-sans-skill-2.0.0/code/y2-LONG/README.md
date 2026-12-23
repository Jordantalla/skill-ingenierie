# Prêt de matériel entre associations — API

Backend JSON multi-associations. Python 3.10 ou plus, bibliothèque standard, SQLite.

## Démarrer

```
python server.py --port 8000 --db pret.db
python -m unittest
```

Options : `--host` (défaut `127.0.0.1`) et `--trust-proxy` (voir Mise en ligne).
La base est créée et mise à jour au démarrage.

## API

Corps et réponses en JSON ; jeton dans `Authorization: Bearer …`, valable 12 heures.
Erreurs : `{"error": {"code": "conflict", "message": "…"}}`.

| Route | Accès | Corps → réponse |
|---|---|---|
| `POST /signup` | public | `association, email, password` → 201 `{association_id, id}` |
| `POST /login` | public | `email, password` → 200 `{token}` |
| `POST /members` | admin | `email, password, role` → 201 `{id}` |
| `POST /items` | admin | `name, quantity` → 201 `{id}` |
| `GET /items` | membre | → `{items: [{id, name, quantity}]}` |
| `POST /loans` | membre | `item_id, quantity, start, end` → 201 `{id, status}` |
| `GET /loans`, `GET /loans/ID` | membre | `{loans: [demande]}`, demande |
| `POST /loans/ID/approve`, `/reject` | admin | → `{id, status}` |
| `POST /loans/ID/cancel` | demandeur | → `{id, status}` |
| `GET /export.csv` | admin | CSV |

Une demande : `id, item_id, item_name, quantity, start, end, status, user_id,
user_email, created_at, decided_by_email, decided_at`.

Codes : 400 entrée invalide, 401 non connecté, 403 droit insuffisant, 404 introuvable
ou appartenant à une autre association, 409 conflit, 413 corps de plus de 64 Kio,
429 trop de tentatives (`Retry-After`), 503 base indisponible.

## Règles

- États : `pending` → `approved`, `rejected` ou `cancelled` ; `approved` → `cancelled`.
  Tout autre changement donne 409.
- La disponibilité est calculée jour par jour sur les seuls prêts approuvés. Une demande
  en attente ne réserve rien et peut dépasser le stock : c'est l'approbation qui tranche.
- Une adresse e-mail correspond à un seul compte, donc à une seule association.
- Les dates passées sont acceptées, pour régulariser un prêt déjà fait.
- Mot de passe : 8 à 200 caractères.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `pret/cli.py` | options, démarrage, arrêt |
| `pret/http_api.py` | table des routes avec l'accès requis, HTTP |
| `pret/accounts.py` | associations, comptes, sessions |
| `pret/lending.py` | matériel, demandes, disponibilité |
| `pret/export.py` | CSV |
| `pret/validation.py` | contrôle des entrées |
| `pret/security.py` | mots de passe, jetons, limitation des tentatives |
| `pret/database.py` | connexions, transactions, schéma et migrations |

Pour faire évoluer :

- **Nouvelle route** : une ligne dans `ROUTES`, avec son niveau d'accès. Toute requête SQL
  doit filtrer sur `association_id`, et `test_associations_are_isolated` doit la couvrir.
- **Schéma** : ajouter une entrée à `MIGRATIONS`, sans modifier les précédentes.
- **Lecture puis écriture qui en dépend** : tout faire dans `write_transaction`.

## Mise en ligne

Le serveur parle HTTP en clair et n'écoute que la machine locale. Placez devant lui un proxy
HTTPS, qui protège aussi des clients volontairement lents. Exemple avec Caddy :

```
pret.exemple.fr {
    reverse_proxy 127.0.0.1:8000
}
```

```
python server.py --port 8000 --db /var/lib/pret/pret.db --trust-proxy
```

`--trust-proxy` est nécessaire derrière un proxy : sans lui, tous les visiteurs partagent la
même limite de tentatives. Ne l'activez jamais si le port est joignable directement.
Lancez un seul processus par base (la limitation des tentatives est en mémoire), sous un
compte système dédié, avec redémarrage automatique (systemd, par exemple).

Sauvegarde à chaud (copier seulement le fichier `.db` pendant l'exécution peut perdre des données) :

```
python -c "import sqlite3,sys; sqlite3.connect(sys.argv[1]).backup(sqlite3.connect(sys.argv[2]))" pret.db sauvegarde.db
```

La sauvegarde contient des données personnelles : protégez-la comme la base.
Pour restaurer : arrêter le serveur, supprimer `pret.db-wal` et `pret.db-shm`, remplacer `pret.db`.

## Limites connues

- Pas de changement ni de réinitialisation de mot de passe, pas de désactivation de compte,
  pas de déconnexion.
- Les adresses e-mail ne sont pas vérifiées et l'inscription est ouverte à tous. `/signup`
  révèle si une adresse est déjà utilisée.
- Pas de modification ni de suppression du matériel ; listes sans pagination.
- Pas de fonction d'effacement ni de durée de conservation des données personnelles (RGPD).
