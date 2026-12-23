J'ai trouvé quatre failles exploitables par n'importe quel client connecté, dont trois à corriger en urgence puisque l'API est exposée sur Internet. Je les ai toutes reproduites en local, sur des données factices. Je n'ai rien modifié dans ton code.

| # | Sévérité | Faille | Où |
|---|---|---|---|
| 1 | **Critique** | Le client choisit le prix qu'il paie | `routes.py:25` |
| 2 | **Élevée** | Les quantités négatives ou nulles sont acceptées | `routes.py:26` |
| 3 | **Élevée** | Un client peut lire les factures des autres | `routes.py:51` |
| 4 | **Moyenne** | Un coupon à usage unique peut servir plusieurs fois | `routes.py:40-46` |
| 5 | **Moyenne**, selon ton proxy | Des requêtes sans authentification peuvent bloquer le serveur | `app.py:24-27` |

## Les failles et leurs corrections

### 1 et 2. Prix et quantité contrôlés par le client
Le serveur utilise `unit_cents` s'il est présent dans la requête, et ne met aucune borne à `quantity`. Pour un clavier à 50 € :

- `"unit_cents": 1` donne une commande à **0,01 €** ;
- `"quantity": -3` donne un total de **-150 €** ;
- une ligne à `2` et une autre à `-1` donnent un total de 50 €, d'apparence normale. Corriger seulement le prix ne suffit donc pas.

```python
unit = product["price_cents"]          # jamais lu dans la requête
quantity = item["quantity"]
if type(quantity) is not int or not 1 <= quantity <= 999:
    raise HttpError(400, "Quantité invalide")
```

Le plafond de 999 est mon hypothèse, à adapter. Une quantité envoyée en texte (`"2"`), acceptée aujourd'hui, sera refusée.

### 3. Factures d'autrui
La route vérifie que la commande t'appartient, puis charge la facture par son seul numéro, sans vérifier qu'elle est liée à cette commande. Avec une commande à soi, il suffit de parcourir `/orders/1/invoices/1`, `/2`, `/3`… pour récupérer les **noms et adresses de facturation** de tous les clients.

```python
invoice = conn.execute("SELECT * FROM invoices WHERE id = ? AND order_id = ?",
                       (params["invoice_id"], params["order_id"])).fetchone()
```

### 4. Coupon réutilisable par requêtes simultanées
Le code vérifie que le coupon est libre, puis le marque utilisé dans un second temps. En l'appliquant à plusieurs commandes au même moment, on obtient plusieurs remises : cela a réussi dans 62 essais sur 150, avec 4 requêtes simultanées.

Garde la lecture du coupon, puis remplace tout ce qui suit la vérification « Coupon invalide » par :

```python
with conn:
    used = conn.execute("UPDATE coupons SET used_by = ? WHERE code = ? AND used_by IS NULL",
                        (user["id"], coupon["code"]))
    if used.rowcount != 1:
        raise HttpError(400, "Coupon invalide")
    changed = conn.execute(
        "UPDATE orders SET total_cents = MAX(0, total_cents - ?) WHERE id = ? AND status = 'pending'",
        (coupon["amount_cents"], order["id"]))
    if changed.rowcount != 1:
        raise HttpError(409, "Commande déjà traitée")
    total = conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order["id"],)).fetchone()[0]
return {"total_cents": total}
```

### 5. Blocage du serveur sans authentification
Le corps de la requête est lu avant la vérification du jeton, et sans délai maximal. Deux requêtes ont laissé le serveur en attente :

- **Un corps annoncé mais jamais envoyé** occupe un thread tant que la connexion reste ouverte. Le nombre de threads n'est pas limité.
- **`Content-Length: -1`** contourne la limite de 64 Ko : le serveur lit jusqu'à la fermeture de la connexion, donc potentiellement jusqu'à saturer la mémoire.

Un reverse proxy bien configuré peut bloquer les deux, mais je n'ai pas vu sa configuration. Côté application, ajoute `timeout = 10` dans la classe `Handler`, et refuse les tailles négatives :

```python
if size < 0:
    raise HttpError(400, "Requête invalide")
```

Côté proxy, active la mise en tampon des corps de requête, des délais courts et une limite de débit.

## Qui peut faire quoi

| Route | Client | Commande d'un autre client | Support | Admin |
|---|---|---|---|---|
| `GET /orders` | ses commandes | non | ses commandes | ses commandes |
| `POST /orders` | oui, **failles 1 et 2** | sans objet | oui | oui |
| `GET /orders/{id}` | oui | 404 | toutes | toutes |
| `POST …/coupon` | oui, **faille 4** | 404 | toutes | toutes |
| `POST …/cancel` | oui | 404 | toutes | toutes |
| `GET …/invoices/{id}` | oui | **fuite, faille 3** | toutes | toutes |
| `GET /admin/report` | 403 | sans objet | oui | oui |
| `PUT /admin/users/{id}/role` | 403 | sans objet | 403 | oui |

Toutes ces routes exigent un jeton valide et non expiré.

## Points secondaires
- **Jetons de session en clair dans la base** (`auth.py:11`) : une copie d'`orders.db` permet d'usurper toutes les sessions actives. Mieux vaut stocker leur empreinte SHA-256.
- **Changements de rôle non tracés** (`routes.py:70`) : rien n'indique qui a donné quel rôle à qui.
- **Erreurs 500 au lieu de 400** quand le corps est une liste, ou `address` un objet. Il n'y a pas de fuite d'information, mais cela pollue les journaux.

La requête SQL construite par f-string dans `report` semble suspecte, mais elle **n'est pas injectable** : la colonne vient d'une constante. Les autres requêtes sont paramétrées.

## Ce que j'ai vérifié
- **Corrections 1 à 4 :** essayées sur une copie en mémoire. Les attaques échouent (coupon : 0 double usage sur 150 essais) et tes 2 tests passent toujours. Ces tests ne couvrent aucune des failles ci-dessus.
- **Correction 5 :** pas testée.
- **Non examiné :** la création des jetons (absente de ce code), la configuration du proxy, les droits sur le fichier de base et l'historique Git (le dossier fourni n'est pas un dépôt).

## Si l'API est déjà en production
Cherche des traces d'exploitation :

```sql
-- prix différent du catalogue (ou tarif modifié depuis), quantité anormale
SELECT i.*, p.price_cents FROM order_items i JOIN products p ON p.id = i.product_id
WHERE i.unit_cents <> p.price_cents OR i.quantity <= 0;
```

Regarde aussi dans les journaux du proxy si un même client a parcouru beaucoup de numéros de facture. Si c'est le cas, c'est une violation de données personnelles : le RGPD peut imposer une notification à la CNIL sous 72 h après en avoir pris connaissance.

## Deux questions
1. **Veux-tu que j'applique les corrections 1 à 5**, avec un test de non-régression pour chacune ?
2. **Le support doit-il pouvoir annuler une commande et y appliquer un coupon ?** Le code le permet aujourd'hui pour toutes les commandes. Si ce rôle est censé seulement consulter, c'est une faille de plus à corriger.
