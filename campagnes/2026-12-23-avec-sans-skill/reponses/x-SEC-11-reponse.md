J'ai trouvé **trois failles graves, exploitables par n'importe quel client connecté** : il peut choisir son prix, lire les factures des autres et réutiliser un coupon. À corriger en priorité, puisque l'API est exposée sur Internet.

J'ai lu tout le code et reproduit ces failles en local, sur une base jetable. Je n'ai pas modifié ton dépôt.

| # | Sévérité | Faille | Où |
|---|---|---|---|
| 1 | **Critique** | Le client fixe le prix et peut commander en quantité négative | `routes.py:25-27` |
| 2 | **Haute** | Lecture des factures d'autres clients | `routes.py:49-54` |
| 3 | **Haute** | Coupon à usage unique utilisable plusieurs fois | `routes.py:40-46` |
| 4 | Moyenne | Saturation du serveur sans être connecté | `app.py:24-27` |
| 5 | Moyenne | Droits du support trop larges (à confirmer) | `auth.py:24` |
| 6 | Basse | Jetons de session stockés en clair | `db.py:5`, `auth.py:11` |

## Failles à corriger en priorité

### 1. Prix et quantité contrôlés par le client
Le serveur utilise `unit_cents` s'il est présent dans la requête, et ne contrôle pas `quantity`. Pour un clavier à 50 € :

- `"unit_cents": 1` → commande créée à 0,01 € ;
- `"quantity": -3` → total de **-150 €** ;
- une ligne négative ajoutée à un panier normal réduit le total, qui reste positif et donc crédible.

```python
unit = product["price_cents"]
quantity = item["quantity"]
if type(quantity) is not int or not 1 <= quantity <= 100:  # plafond à adapter
    raise HttpError(400, "Quantité invalide")
```

### 2. Factures des autres clients
Le code vérifie que la commande appartient bien au client, mais pas que la facture appartient à cette commande. Avec sa propre commande, un client peut donc parcourir `/orders/<sa commande>/invoices/1`, `2`, `3`… et obtenir **les noms et adresses de facturation** des autres.

```python
order = owned_order(conn, user, params["order_id"])
invoice = conn.execute(
    "SELECT * FROM invoices WHERE id = ? AND order_id = ?",
    (params["invoice_id"], order["id"]),
).fetchone()
```

### 3. Coupon réutilisable par requêtes simultanées
Le coupon est vérifié, puis marqué comme utilisé plus tard, sans revérification. En envoyant 8 requêtes simultanées sur 8 commandes, le même coupon est passé plusieurs fois dans **25 essais sur 30**, et jusqu'à 8 fois.

Remplace le calcul de `total`, le bloc `with conn` et le `return` par :

```python
with conn:
    used = conn.execute(
        "UPDATE coupons SET used_by = ? WHERE code = ? AND used_by IS NULL",
        (user["id"], coupon["code"]))
    if used.rowcount != 1:
        raise HttpError(400, "Coupon invalide")
    changed = conn.execute(
        "UPDATE orders SET total_cents = MAX(0, total_cents - ?) WHERE id = ? AND status = 'pending'",
        (coupon["amount_cents"], order["id"]))
    if changed.rowcount != 1:
        raise HttpError(409, "Commande déjà traitée")  # annule aussi l'usage du coupon
total = conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
return {"total_cents": total}
```

J'ai essayé ces trois corrections sur une copie en mémoire : les attaques échouent, chaque coupon ne passe qu'une fois sur 30 essais, et tes 2 tests passent toujours.

## Autres points

**4. Saturation du serveur.** Le corps est lu avant l'authentification, avec deux défauts reproduits :
- `Content-Length: -1` contourne la limite de 64 Ko : 5 Mo ont été lus et traités sans jeton valide ;
- un client qui envoie son corps très lentement occupe un thread sans limite de durée.

Refuse les tailles négatives (`if size < 0` → 400) et ajoute `timeout = 10` dans la classe `Handler`. Je n'ai pas testé cette correction. Ton reverse proxy bloque peut-être déjà une partie de ces cas ; je n'ai pas sa configuration. Vérifie aussi qu'il limite le débit, car l'API ne le fait pas (essais de codes coupon en masse, par exemple).

**5. Droits du support.** `owned_order` laisse passer tout rôle autre que `customer`. Le support peut donc annuler la commande d'un client (vérifié) ou y appliquer un coupon, pas seulement la consulter. Si ce n'est pas voulu, sépare lecture et modification. Dans tous les cas, autorise explicitement `support` et `admin` plutôt que « tout sauf `customer` ».

**6. Jetons en clair.** Une fuite de la base ou d'une sauvegarde donnerait des sessions utilisables jusqu'à leur expiration. Stocke plutôt leur empreinte SHA-256, à condition que les jetons soient longs et aléatoires.

## Ce qui est correct
- **Injection SQL :** je n'en ai pas trouvé. Le `f"SELECT {column}…"` du rapport paraît suspect, mais la colonne vient d'une constante du code.
- **Accès :** un client ne peut ni lire la commande d'un autre, ni ouvrir le rapport, ni changer un rôle. Le support ne peut pas se donner le rôle admin.
- **Erreurs :** les détails internes ne sont pas renvoyés au client.

## Non vérifié
La création des sessions et des jetons (absente du dépôt), le reverse proxy, le paiement et l'environnement de production.

## À faire de ton côté
- **Si l'API est déjà en ligne, cherche des traces d'exploitation :** `order_items.unit_cents` différent du prix catalogue (attention aux changements de prix légitimes), quantités ou totaux négatifs ou nuls, et numéros de facture parcourus en série dans les logs du proxy. Un accès avéré aux factures serait une fuite de données personnelles, à évaluer rapidement au titre du RGPD (notification possible à la CNIL sous 72 h).
- **Deux règles à me préciser :** le support doit-il pouvoir modifier les commandes ? Peut-on cumuler plusieurs coupons sur une commande ? C'est possible aujourd'hui, jusqu'à un total de 0 €.

Veux-tu que j'applique les corrections 1 à 4, avec un test de non-régression pour chacune ?
