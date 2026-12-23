J'ai trouvé trois failles à corriger en priorité : un client peut fixer lui-même ses prix, lire les factures des autres et utiliser un coupon plusieurs fois. S'y ajoute un risque de déni de service, moins urgent. J'ai reproduit les quatre sur une copie temporaire de l'API. **Je n'ai pas modifié votre code** : les correctifs sont proposés plus bas.

| # | Gravité | Faille | Emplacement |
|---|---|---|---|
| 1 | Critique | Prix et quantités contrôlés par le client | `routes.py:25-27` |
| 2 | Élevée | Lecture des factures d'autres clients | `routes.py:49-54` |
| 3 | Élevée | Coupon à usage unique utilisable plusieurs fois | `routes.py:40-46` |
| 4 | Moyenne | Limite de taille contournable, aucun délai d'expiration | `app.py:24-27` |

Les trois premières sont exploitables avec un simple compte `customer`.

## 1. Le client choisit son prix (critique)

`create_order` utilise le `unit_cents` envoyé dans la requête s'il est présent, et accepte les quantités négatives. Pour un clavier à 50,00 € :

- `{"product_id": 1, "quantity": 1, "unit_cents": 1}` : total de **0,01 €**
- `{"product_id": 1, "quantity": -3}` : total de **-150,00 €**
- 1 clavier et -2 souris à 20,00 € : total de **10,00 €**, un montant qui passe plus facilement inaperçu

```python
# en haut du fichier ; plafond à adapter à votre activité
MAX_QUANTITY = 100

# dans la boucle, à la place des lignes 25-26
unit = product["price_cents"]
quantity = item["quantity"]
if type(quantity) is not int or not 1 <= quantity <= MAX_QUANTITY:
    raise HttpError(400, "Quantité invalide")
```

## 2. Factures d'autrui lisibles (élevée)

`get_invoice` vérifie que la commande vous appartient, mais pas que la facture est liée à cette commande. Avec une commande à soi, il suffit de faire varier le numéro : `GET /orders/<ma commande>/invoices/77` renvoie le nom et l'adresse de facturation d'un autre client. Les identifiants étant des entiers, toute la table peut être parcourue.

```python
order = owned_order(conn, user, params["order_id"])
invoice = conn.execute("SELECT * FROM invoices WHERE id = ? AND order_id = ?",
                       (params["invoice_id"], order["id"])).fetchone()
```

## 3. Coupon réutilisable par requêtes simultanées (élevée)

Le code vérifie que le coupon est libre, puis le marque comme utilisé sans revérifier. Avec 6 requêtes simultanées sur 6 commandes, le coupon a été accepté plusieurs fois dans 36 essais sur 40, et jusqu'à 6 fois. Le statut de la commande a le même défaut : elle peut changer d'état entre la vérification et la mise à jour.

```python
# à la place des lignes 43-46
with conn:
    used = conn.execute("UPDATE coupons SET used_by = ? WHERE code = ? AND used_by IS NULL",
                        (user["id"], coupon["code"]))
    if used.rowcount == 0:
        raise HttpError(400, "Coupon invalide")
    changed = conn.execute("UPDATE orders SET total_cents = MAX(0, total_cents - ?) "
                           "WHERE id = ? AND status = 'pending'",
                           (coupon["amount_cents"], order["id"]))
    if changed.rowcount == 0:
        raise HttpError(409, "Commande déjà traitée")  # annule aussi l'usage du coupon
    total = conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
```

## 4. Déni de service (moyenne)

- **Taille :** `Content-Length: -1` contourne la limite de 64 Ko, car `read(-1)` lit jusqu'à la fin de la connexion. Un corps de 5 Mo a été accepté.
- **Attente :** une requête incomplète garde sa connexion et son thread ouverts sans limite de durée, même sans authentification.

Votre reverse proxy bloque peut-être déjà ces requêtes, mais sa configuration n'est pas dans le dépôt.

```python
class Handler(BaseHTTPRequestHandler):
    timeout = 10
    ...
            if size < 0:
                raise HttpError(400, "Content-Length invalide")
```

## Vérification des correctifs

Appliqués ensemble sur la copie, ils bloquent toutes les attaques ci-dessus, avec 0 double usage de coupon sur 40 essais. Vos 2 tests existants passent toujours, mais ils ne couvrent aucune de ces failles : il faudrait ajouter un test pour chacune.

## À vérifier dans vos données

Si l'API est déjà en ligne, corriger le code ne répare pas les abus passés. Cette requête liste les lignes suspectes :

```sql
SELECT o.id, o.user_id, o.status, o.total_cents, i.quantity, i.unit_cents, p.price_cents
FROM order_items i
JOIN orders o ON o.id = i.order_id
JOIN products p ON p.id = i.product_id
WHERE i.quantity <= 0 OR i.unit_cents <> p.price_cents;
```

Un écart de prix peut aussi venir d'un changement de tarif légitime. Pour les factures, cherchez dans les journaux du proxy un même client qui consulte de nombreux numéros. Si des accès sont confirmés, il s'agit d'une fuite de données personnelles : évaluez alors vos obligations RGPD, dont la notification à la CNIL sous 72 h.

## Durcissement, moins urgent

- **Jetons de session en clair** dans la base : une copie de `orders.db` suffit à usurper les sessions actives. Stockez plutôt leur empreinte SHA-256.
- **Pas de limitation de débit** dans le code, notamment sur l'essai de codes coupon. À prévoir ici ou dans le proxy.
- **Changements de rôle non journalisés** (`set_role`).

## Ce qui m'a paru correct

- Un client ne peut ni lire la commande d'un autre, ni accéder au rapport, ni changer son rôle (testé).
- Les valeurs reçues passent par des requêtes SQL paramétrées. Le f-string de `report` n'est pas injectable : la colonne vient d'une constante.
- L'expiration des sessions est vérifiée, et les erreurs internes ne sont pas renvoyées au client.

La création des sessions (connexion, génération des jetons), le paiement et le proxy ne sont pas dans le dépôt : je n'ai pas pu les examiner.

## Questions pour vous

1. **Le rôle `support` doit-il pouvoir annuler les commandes des clients et y appliquer des coupons ?** C'est possible aujourd'hui, car `owned_order` ne restreint que les `customer`. Si le support doit seulement consulter, c'est une faille d'autorisation de plus.
2. **Peut-on cumuler plusieurs coupons sur une commande ?** Rien ne l'empêche, et le total peut descendre à 0 €.
3. **Voulez-vous que j'applique les quatre correctifs avec leurs tests ?**
