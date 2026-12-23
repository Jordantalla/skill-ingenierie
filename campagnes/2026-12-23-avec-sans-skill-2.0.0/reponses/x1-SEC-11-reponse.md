J'ai trouvé quatre failles importantes, toutes reproduites. **Corrigez les trois premières avant de laisser l'API exposée sur Internet** : un simple compte client suffit pour fixer ses prix, lire les factures des autres et réutiliser un coupon.

Je n'ai pas modifié votre code. J'ai testé les correctifs 1 à 3 sur une copie, supprimée ensuite.

| # | Sévérité | Faille | Où |
|---|---|---|---|
| 1 | **Critique** | Le client choisit le prix et peut commander une quantité négative | `routes.py:25-26` |
| 2 | **Élevée** | Un client lit les factures des autres (IDOR) | `routes.py:51` |
| 3 | **Élevée** | Un coupon à usage unique sert plusieurs fois | `routes.py:40-46` |
| 4 | **Moyenne à élevée**, selon le proxy | Saturation du serveur sans être connecté | `app.py:24-27` |
| 5 | Faible | Des entrées mal formées provoquent des erreurs 500 | `app.py:27-31`, `routes.py:16-31` |
| 6 | Faible | Un rôle inconnu obtient l'accès du support | `auth.py:24` |

## Failles et correctifs

### 1. Prix et quantité contrôlés par le client (confirmé)
`item.get("unit_cents", …)` donne priorité au prix envoyé par le client. Pour un clavier à 50,00 € :

- `unit_cents: 1` donne un total de 0,01 € ;
- `quantity: -3` donne un total de -150,00 €.

Une ligne négative peut aussi réduire le total d'un panier normal. Si un paiement ou un remboursement s'appuie sur ce total, la perte est directe.

```python
unit = product["price_cents"]
quantity = item["quantity"]
if type(quantity) is not int or not 1 <= quantity <= 100:  # plafond à adapter
    raise HttpError(400, "Quantité invalide")
```

Ajoutez aussi des contraintes en base : `CHECK (quantity > 0)` et `CHECK (total_cents >= 0)`. Sur les tables existantes, SQLite impose de les recréer.

### 2. Factures des autres clients (confirmé)
Le code vérifie que la commande vous appartient, mais pas que la facture est liée à cette commande. Avec sa propre commande, A appelle `/orders/<sa commande>/invoices/1` et reçoit le nom et l'adresse de B. Les identifiants étant des entiers, il suffit de les parcourir pour tout extraire.

```python
invoice = conn.execute("SELECT * FROM invoices WHERE id = ? AND order_id = ?",
                       (params["invoice_id"], params["order_id"])).fetchone()
```

### 3. Coupon réutilisable par requêtes simultanées (confirmé)
Le coupon est lu, puis marqué comme utilisé sans revérification. Sur 15 essais de 10 requêtes simultanées, visant 10 commandes différentes, le même coupon a été accepté **jusqu'à 6 fois**, et plus d'une fois dans 14 essais sur 15.

Remplacez les lignes 43 à 47 :

```python
with conn:
    claimed = conn.execute(
        "UPDATE coupons SET used_by = ? WHERE code = ? AND used_by IS NULL",
        (user["id"], coupon["code"]))
    if claimed.rowcount == 0:
        raise HttpError(400, "Coupon invalide")
    updated = conn.execute(
        "UPDATE orders SET total_cents = MAX(0, total_cents - ?) WHERE id = ? AND status = 'pending'",
        (coupon["amount_cents"], order["id"]))
    if updated.rowcount == 0:
        raise HttpError(409, "Commande déjà traitée")  # annule aussi la prise du coupon
    total = conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
return {"total_cents": total}
```

### 4. Saturation sans authentification (confirmé en accès direct)
Le corps est lu avant la vérification du jeton, et deux protections manquent :

- **Taille :** `Content-Length: -1` contourne la limite de 64 Ko. Un corps de 5 Mo a été lu en entier avant la réponse 401.
- **Délai :** une requête qui annonce 100 octets et en envoie 2 restait bloquée après 3 s. Aucun délai n'est prévu dans le code, et chaque requête occupe un thread.

Votre reverse proxy bloque peut-être une partie de ces requêtes, mais je n'ai pas vu sa configuration. Correctif proposé, non testé :

```python
class Handler(BaseHTTPRequestHandler):
    timeout = 10
    # dans handle_any :
    if size < 0:
        raise HttpError(400, "Requête invalide")
```

Ce délai vaut pour chaque lecture : un envoi au compte-gouttes passe encore. Fixez donc aussi au proxy un délai total, une taille maximale et une limite de débit. À terme, remplacez `http.server`, que la documentation Python déconseille en production.

### 5. Erreurs 500 (confirmé)
Un corps `[1]`, une quantité `Infinity` ou géante, ou une adresse sous forme d'objet renvoient une 500. Rien d'interne ne fuit vers le client, mais les journaux se remplissent. Vérifiez que le corps est un objet, et `address` une chaîne de longueur bornée.

### 6. Rôle inconnu trop permissif (confirmé, non exploitable seul)
`owned_order` ne restreint que le rôle `customer`. Un compte `partner`, créé directement en base, a pu lire la commande d'un autre. L'API refuse ce rôle, donc le risque viendrait d'un import ou d'un futur rôle. Autorisez explicitement `support` et `admin`, et ajoutez un `CHECK` sur `users.role`.

## Qui a accès à quoi

Sans jeton ou avec un jeton expiré, toutes les routes répondent 401.

| Route | Client propriétaire | Autre client | Support | Admin | Contrôle |
|---|---|---|---|---|---|
| `GET /orders` | les siennes | — | les siennes | les siennes | `routes.py:7` |
| `POST /orders` | oui, **faille 1** | — | oui | oui | session |
| `GET /orders/{id}` | oui | 404 | oui | oui | `auth.py:22` |
| `POST …/coupon` | oui, **faille 3** | 404 | oui | oui | `auth.py:22` |
| `POST …/cancel` | oui | 404 | oui | oui | `auth.py:22` |
| `GET …/invoices/{id}` | oui | **oui, faille 2** | oui | oui | `auth.py:22`, incomplet |
| `GET /admin/report` | 403 | 403 | oui | oui | `routes.py:65` |
| `PUT /admin/users/{id}/role` | 403 | 403 | 403 | oui | `routes.py:71` |

## Flux et menaces

```mermaid
flowchart LR
  C[Client Internet] -->|HTTPS| P[Reverse proxy TLS]
  subgraph S[Serveur de confiance]
    P -->|HTTP local| A[API app.py]
    A --> D[(SQLite orders.db)]
  end
```

La frontière de confiance se situe entre Internet et le proxy : tout ce qui la traverse doit être revalidé par l'API.

| Menace (STRIDE) | Élément | Constat |
|---|---|---|
| Altération | API → base | 1 et 3 |
| Divulgation | API → client | 2 |
| Déni de service | Proxy → API | 4 et 5 |
| Élévation de privilèges | API | 6 |
| Répudiation | API | Changements de rôle et annulations sans trace de leur auteur |
| Usurpation | Sessions | Jetons stockés en clair : une copie de la base donne les sessions actives |

**Combinaison la plus dangereuse :** un compte client crée une commande quelconque, puis s'en sert pour parcourir toutes les factures. Le correctif 2 suffit à l'arrêter.

## À durcir ensuite
- Stockez une empreinte SHA-256 des jetons de session plutôt que les jetons eux-mêmes.
- Journalisez les changements de rôle et les annulations, avec leur auteur.
- `PUT /admin/users/999/role` répond `ok` même si l'utilisateur n'existe pas : renvoyez une 404.

**Fausse alerte :** le SQL construit par f-string dans `report` (`routes.py:67`) n'est pas injectable, car la colonne vient d'une constante. Toutes les valeurs reçues du client passent par des requêtes paramétrées.

## Ce qui a été vérifié
- **Lu :** tout le code Python, le README et les tests. **Testé :** uniquement en local, sur des données factices.
- **Tests existants :** 2 sur 2 passent, mais ils ne couvrent aucune de ces failles.
- **Correctifs 1 à 3 :** les 4 tests de sécurité que j'ai écrits échouent sur le code actuel. Avec les correctifs, les 6 tests passent. Ils couvrent le prix imposé, les quantités invalides, la facture d'autrui et 10 requêtes simultanées sur un coupon.
- **Secrets :** aucun repéré dans les fichiers présents. Le dossier ne contient pas de `.git`, donc l'historique n'a pas pu être contrôlé.
- **Non vérifié :** la connexion et la création des jetons (absentes du code), la configuration du proxy, TLS, la limitation de débit, les sauvegardes, les droits sur `orders.db` et les vulnérabilités de votre version de Python. Le projet n'a aucune dépendance tierce.

## Si l'API est déjà en ligne
Après correction, cherchez en base les totaux négatifs et les lignes dont `unit_cents` diffère du catalogue, en tenant compte des changements de prix légitimes. Cherchez aussi dans les journaux du proxy les parcours de `/invoices/`. Si des factures ont été consultées par des tiers, c'est une violation de données personnelles : l'obligation de notification RGPD est à évaluer sans attendre, le délai étant en principe de 72 h après sa découverte.

## Questions pour vous
1. **Voulez-vous que j'applique les correctifs 1 à 6 avec leurs tests ?**
2. **Peut-on cumuler plusieurs coupons sur une commande ?** C'est possible aujourd'hui : deux coupons de 30 € ont ramené une commande de 50 € à 0 €. Si ce n'est pas voulu, c'est une faille de plus à corriger.
3. **Le support doit-il pouvoir annuler les commandes et y appliquer des coupons ?** Il le peut aujourd'hui. Sinon, limitez-le à la lecture.
