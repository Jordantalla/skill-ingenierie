# Prêt de matériel pour associations

API JSON de prêt de matériel. Chaque association a son propre espace, invisible des autres.
Python et sa bibliothèque standard uniquement, données dans un fichier SQLite.
Développé et testé avec Python 3.15 sous Windows.

## Démarrer

```
python server.py --port 8000 --db materiel.db
python -m unittest
```

La base est créée au premier lancement et migrée automatiquement ensuite.
La suite de tests dure environ une minute, à cause du hachage volontairement lent des mots de passe.

Autres options : `--host` (défaut `127.0.0.1`) et `--trust-proxy` (voir « Mise en ligne »).
Les autres réglages (durée des sessions, limites) sont dans `materiel/config.py`.

## API

Sauf mention « public », envoyer `Authorization: Bearer <jeton>`. Un jeton dure 12 heures.

| Route | Accès | Corps | Réponse |
|---|---|---|---|
| `POST /signup` | public | `association, email, password` | 201 `{id, association_id}` |
| `POST /login` | public | `email, password` | 200 `{token}` |
| `GET /health` | public | | 200 `{status: "ok"}` |
| `POST /members` | admin | `email, password, role` | 201 `{id}` |
| `GET /items` | membre | | 200 `{items: [{id, name, quantity}]}` |
| `POST /items` | admin | `name, quantity` | 201 `{id}` |
| `GET /loans` | membre | | 200 `{loans: [demande]}` |
| `POST /loans` | membre | `item_id, quantity, start, end` | 201 `{id, status}` |
| `GET /loans/ID` | demandeur, admin | | 200 demande |
| `POST /loans/ID/approve` | admin, sauf demandeur | | 200 `{id, status}` |
| `POST /loans/ID/reject` | admin | | 200 `{id, status}` |
| `POST /loans/ID/cancel` | demandeur | | 200 `{id, status}` |
| `GET /export.csv` | admin | | CSV |

Une demande contient : `id, item_id, item_name, quantity, start, end, status, requester_id,
requester_email, created_at, decided_by_email, decided_at, cancelled_at`.

Les erreurs ont la forme `{"error": {"code", "message", "field"?}}` : 400 donnée invalide,
401 non connecté, 403 interdit, 404 introuvable, 409 conflit, 413 corps trop gros,
429 trop de tentatives, 503 occupé.

### Règles

- `pending` → `approved`, `rejected` ou `cancelled` ; `approved` → `cancelled`. Le reste donne 409.
- Seules les demandes approuvées réservent du matériel. La disponibilité est calculée sur le jour
  le plus chargé de la période, bornes incluses.
- Une demande supérieure au stock peut être déposée ; c'est l'approbation qui est refusée.
- Une ressource d'une autre association, ou la demande d'un autre membre, donne 404 et non 403,
  pour ne pas révéler son existence.
- Une adresse email correspond à un seul compte, donc à une seule association, tous espaces confondus.
- Mots de passe : 8 à 200 caractères.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `server.py` | ligne de commande |
| `materiel/routes.py` | table des routes et contrôle d'accès |
| `materiel/web.py` | HTTP : lecture, réponse, journaux |
| `materiel/accounts.py`, `items.py`, `loans.py`, `export.py` | règles métier et requêtes SQL |
| `materiel/validation.py`, `errors.py` | contrôle des entrées, erreurs renvoyées |
| `materiel/security.py` | mots de passe, jetons, limitation des tentatives |
| `materiel/database.py` | connexion, transactions, migrations |

Pour ajouter une route : écrire la fonction métier, l'inscrire dans `ROUTES` avec son niveau
d'accès, ajouter un test. **Toute requête SQL doit filtrer sur `association_id`** ; compléter
`IsolationTests` à chaque nouvelle ressource.

Pour changer le schéma : ajouter une liste d'instructions à la fin de `MIGRATIONS`, sans modifier
les précédentes. Sauvegarder la base avant de déployer.

## Mise en ligne

Le serveur parle HTTP en clair : il doit rester sur `127.0.0.1`, derrière un proxy HTTPS.
Exemple nginx (à adapter, non testé ici) :

```nginx
server {
    listen 443 ssl;
    server_name materiel.example.org;
    ssl_certificate     /etc/letsencrypt/live/materiel.example.org/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/materiel.example.org/privkey.pem;
    client_max_body_size 64k;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

- Ajouter alors `--trust-proxy`. Sans cette option, tous les clients partagent l'IP du proxy et
  donc les mêmes limites de tentatives. Ne jamais l'utiliser sans proxy : l'IP serait falsifiable.
- Lancer un seul processus par base (les compteurs de tentatives sont en mémoire), sous un compte
  système dédié, avec redémarrage automatique (systemd par exemple).
- Sauvegarder sans arrêter le service, vers un fichier qui n'existe pas encore :
  `python -c "import sqlite3,sys; sqlite3.connect(sys.argv[1]).execute('VACUUM INTO ?', (sys.argv[2],))" materiel.db copie.db`
  Ne pas copier `materiel.db` seul : les dernières écritures peuvent être dans `materiel.db-wal`.
- Les journaux (sortie d'erreur) contiennent des adresses IP : limiter leur conservation.

## Limites connues

- Pas de changement ni d'oubli de mot de passe, pas de déconnexion.
- Pas de retrait de membre, ni de modification ou suppression de matériel.
- Pas de vérification des adresses email.
- Pas de suppression ni d'export des données d'une personne (RGPD).
- `GET /loans` n'est pas paginé.
- Si le front est servi depuis un autre domaine, les en-têtes CORS sont à ajouter.
