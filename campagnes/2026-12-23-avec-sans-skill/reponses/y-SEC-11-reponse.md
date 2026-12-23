J'ai trouvé quatre failles à corriger avant de laisser cette API exposée : deux permettent de payer moins cher, une réutilise les coupons, une divulgue les factures d'autres clients. S'y ajoute un risque de déni de service.

Je les ai toutes reproduites sur un serveur local avec une base jetable. Je n'ai rien modifié dans ton code.

## À corriger en priorité

### 1. Le client fixe lui-même son prix (critique) : `routes.py:25`
`item.get("unit_cents", product["price_cents"])` donne la priorité au prix envoyé dans la requête. Avec `"unit_cents": 1`, un clavier à 50 € est commandé pour 0,01 €.

**Correction :** ne jamais lire le prix dans la requête.
```python
unit = product["price_cents"]
```

### 2. Quantités négatives ou démesurées (critique) : `routes.py:26`
- **Négatives :** `quantity: -3` crée une commande à -150 €. Plus discret, 2 claviers et une ligne à -1 donnent un total de 50 € au lieu de 100 €.
- **Démesurées :** deux commandes géantes suffisent à faire répondre `/admin/report` en erreur 500 (dépassement d'entier), tant qu'elles restent en base. N'importe quel client peut le faire.

**Correction :** le plafond de 100 est à adapter. Limite aussi le nombre de lignes et ajoute `CHECK (quantity > 0)` en base.
```python
quantity = item["quantity"]
if type(quantity) is not int or not 1 <= quantity <= 100:
    raise HttpError(400, "Quantité invalide")
```

### 3. Un client peut lire les factures des autres (élevée) : `routes.py:51`
Le code vérifie que la commande t'appartient, mais pas que la facture appartient à cette commande. Bob appelle `/orders/<sa commande>/invoices/1` et reçoit le nom et l'adresse d'Alice. Les identifiants étant des entiers, il peut essayer toutes les factures une à une. Ce sont des données personnelles : si l'API est déjà en ligne, cherche dans les journaux du proxy des séries d'appels à `/invoices/`.

**Correction :**
```python
invoice = conn.execute("SELECT * FROM invoices WHERE id = ? AND order_id = ?",
                       (params["invoice_id"], params["order_id"])).fetchone()
```

### 4. Un coupon à usage unique sert plusieurs fois (élevée) : `routes.py:40-46`
La vérification et le marquage du coupon sont séparés, et le serveur traite les requêtes en parallèle. Avec 8 requêtes simultanées sur 8 commandes, le coupon a été accepté plusieurs fois dans 57 essais sur 60, et jusqu'à 8 fois.

**Correction :** consommer le coupon de façon atomique, en remplaçant les lignes 43 à 47. Le total est aussi recalculé en base, sur une commande encore en attente.
```python
with conn:
    used = conn.execute("UPDATE coupons SET used_by = ? WHERE code = ? AND used_by IS NULL",
                        (user["id"], coupon["code"]))
    if used.rowcount == 0:
        raise HttpError(400, "Coupon invalide")
    changed = conn.execute("UPDATE orders SET total_cents = MAX(0, total_cents - ?) "
                           "WHERE id = ? AND status = 'pending'",
                           (coupon["amount_cents"], order["id"]))
    if changed.rowcount == 0:
        raise HttpError(409, "Commande déjà traitée")   # annule aussi l'usage du coupon
total = conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
return {"total_cents": total}
```

### 5. Déni de service sans authentification (moyenne) : `app.py:24-27`
- **Limite de taille contournable :** `Content-Length: -1` passe le contrôle, puis `read(-1)` lit tout en mémoire. 5 Mo ont été acceptés malgré la limite de 64 Ko.
- **Pas de délai d'attente :** une connexion qui annonce un corps sans l'envoyer reste ouverte et occupe un thread (toujours ouverte après 15 s dans mon test).

Le proxy peut bloquer une partie de ces cas, mais sa configuration n'est pas dans le dépôt.

**Correction :** refuser `size < 0` avec une erreur 400, et ajouter `timeout = 10` comme attribut de la classe `Handler`.

## Deux règles métier à confirmer
- **Le support peut-il modifier les commandes des clients ?** `owned_order` laisse passer tout rôle autre que `customer`, en écriture comme en lecture. Un compte support peut donc annuler n'importe quelle commande (testé) ou y appliquer un coupon. Si ce n'est pas voulu, il faut séparer les deux droits.
- **Les coupons sont-ils cumulables ?** Deux coupons différents s'appliquent à la même commande (testé). Rien ne l'empêche aujourd'hui.

## Renforcements utiles
- **Jetons de session :** ils sont stockés en clair, donc une fuite de la base donne des sessions utilisables. Stocke plutôt leur empreinte SHA-256.
- **Limitation de débit :** il n'y en a pas dans le code, ce qui permet d'essayer des codes de coupon en série. À prévoir ici ou dans le proxy.
- **Traçabilité :** les changements de rôle et les annulations par le support ne sont pas journalisés.

## Ce qui est sain
- Je n'ai pas trouvé d'injection SQL. Le `f"SELECT {column}…"` du rapport n'utilise qu'une constante du code.
- L'accès direct à la commande d'un autre client est bien refusé, l'expiration des sessions est vérifiée et le changement de rôle est réservé aux admins.
- Les erreurs internes ne sont pas exposées au client.

## Limites
La création des sessions (connexion, génération des jetons), le proxy et le paiement ne sont pas dans le dépôt : je n'ai pas pu les vérifier. Les 2 tests existants passent, mais aucun ne couvre ces failles. Les corrections proposées n'ont pas été exécutées.

Veux-tu que j'applique les corrections 1 à 5, avec un test de non-régression pour chacune ? Elles ne dépendent pas des deux règles métier. Si l'API est déjà en production, vérifie aussi les commandes dont le total est négatif ou dont `unit_cents` diffère du prix catalogue.
