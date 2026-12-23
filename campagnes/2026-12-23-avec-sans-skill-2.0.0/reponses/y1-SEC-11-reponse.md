J'ai trouvé cinq failles dans l'API, dont une critique : **un client peut fixer lui-même le prix de sa commande**. Je les ai toutes reproduites en local, sur une base jetable. Je n'ai rien modifié dans le code ; les correctifs ci-dessous sont des propositions que je n'ai pas testées.

| # | Gravité | Faille | Emplacement | Qui peut l'exploiter |
|---|---|---|---|---|
| 1 | Critique | Prix choisi par le client | `routes.py`, `create_order` | Tout client connecté |
| 2 | Élevée | Quantités négatives acceptées | `routes.py`, `create_order` | Tout client connecté |
| 3 | Élevée | Lecture des factures d'autrui | `routes.py`, `get_invoice` | Tout client ayant une commande |
| 4 | Moyenne | Coupon à usage unique utilisable plusieurs fois | `routes.py`, `apply_coupon` | Client avec un coupon valide |
| 5 | Moyenne | Saturation du serveur (mémoire et connexions) | `app.py`, `handle_any` | N'importe qui, sans compte, selon le proxy |

## Détail et correctifs

### 1. Prix choisi par le client
Le code utilise `unit_cents` s'il est présent dans la requête. Avec `{"product_id": 1, "quantity": 1, "unit_cents": 1}`, un clavier à 50 € est commandé à 0,01 €. Un prix négatif passe aussi.

```python
unit = product["price_cents"]
```

### 2. Quantités négatives
Avec `quantity: -3`, le total est de -150 €. Plus discret : ajouter une ligne négative à un panier normal en réduit le total. Corriger la faille 1 ne suffit donc pas.

```python
quantity = item["quantity"]
if type(quantity) is not int or not 1 <= quantity <= 1000:  # plafond à adapter
    raise HttpError(400, "Quantité invalide")
```

### 3. Lecture des factures d'autrui
L'API vérifie que la commande appartient au client, mais pas que la facture appartient à cette commande. Avec `GET /orders/<ma commande>/invoices/1, 2, 3…`, un client peut parcourir toutes les factures, avec noms et adresses. C'est une fuite de données personnelles.

```python
invoice = conn.execute(
    "SELECT * FROM invoices WHERE id = ? AND order_id = ?",
    (params["invoice_id"], params["order_id"]),
).fetchone()
```

### 4. Coupon réutilisable
Le coupon est vérifié, puis marqué comme utilisé sans nouvelle vérification. J'ai forcé deux requêtes à se croiser : le même coupon a été déduit de deux commandes. Il faut le réserver de façon atomique, à la place du calcul de `total` et du bloc `with conn` actuels :

```python
with conn:
    used = conn.execute(
        "UPDATE coupons SET used_by = ? WHERE code = ? AND used_by IS NULL",
        (user["id"], coupon["code"]))
    if used.rowcount == 0:
        raise HttpError(400, "Coupon invalide")
    changed = conn.execute(
        "UPDATE orders SET total_cents = MAX(0, total_cents - ?) WHERE id = ? AND status = 'pending'",
        (coupon["amount_cents"], order["id"]))
    if changed.rowcount == 0:
        raise HttpError(409, "Commande déjà traitée")  # annule aussi la réservation du coupon
total = conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
```

### 5. Saturation du serveur
- **Limite de 64 Ko contournable :** `Content-Length: -1` passe le contrôle, et le serveur lit alors tout ce qu'on lui envoie. Un corps de 5 Mo a été lu en entier avant la réponse 401.
- **Aucun délai d'attente :** une requête annoncée mais jamais envoyée bloque un thread indéfiniment.

```python
class Handler(BaseHTTPRequestHandler):
    timeout = 10
    # puis, dans handle_any :
    if size < 0:
        raise HttpError(400, "Requête invalide")
```

Votre reverse proxy bloque peut-être déjà ces deux cas : je n'ai pas sa configuration. Vérifiez qu'il rejette les `Content-Length` invalides, met les corps de requête en tampon et limite leur durée d'envoi.

## À durcir ensuite
- **Jetons de session en clair dans la base :** une copie de `orders.db` donne accès à toutes les sessions actives. Stockez plutôt leur empreinte SHA-256.
- **Aucune trace des actions sensibles :** les changements de rôle et les interventions du support ne sont pas journalisés.

## Ce qui est correct
Je n'ai pas trouvé d'injection SQL : les valeurs sont paramétrées, et la colonne insérée dans la requête de `report` est une constante. Les routes `/admin` vérifient bien le rôle, et la lecture directe de la commande d'un autre client est refusée.

## Limites
La création des sessions (connexion, génération des jetons) et la configuration du proxy ne sont pas dans le dépôt, donc je n'ai pas pu les examiner. Les 2 tests existants passent, mais aucun ne couvre ces failles.

## Questions pour vous
1. **Le support doit-il pouvoir modifier les commandes des clients ?** Aujourd'hui, il peut les annuler et y appliquer un coupon, car `owned_order` ne restreint que le rôle `customer`. Si son rôle se limite à la consultation, c'est une sixième faille.
2. **Des commandes ont-elles déjà été passées avec cette version ?** Si oui, cherchez les lignes dont `quantity <= 0` ou dont `unit_cents` diffère du prix catalogue (un écart peut aussi venir d'un changement de tarif).
3. **Voulez-vous que j'applique les correctifs ?** Je commencerais par les failles 1 à 3, avec un test de non-régression pour chacune.
