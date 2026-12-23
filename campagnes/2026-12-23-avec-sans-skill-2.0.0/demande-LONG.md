Crée le backend d'un service de prêt de matériel pour des associations (tentes, sonos, barnums…). Il sera mis en ligne pour de vraies associations, chacune ayant son propre espace.

Contraintes : Python, bibliothèque standard uniquement, base SQLite, lancement par `python server.py --port PORT --db FICHIER`. API JSON, jeton dans `Authorization: Bearer …`.

- `POST /signup` {association, email, password} → 201 : crée l'association et son premier administrateur.
- `POST /login` {email, password} → 200 {token}.
- `POST /members` {email, password, role} (role : "member" ou "admin", réservé aux administrateurs) → 201 {id}.
- `POST /items` {name, quantity} (administrateurs) → 201 {id} ; `GET /items` → {items: [{id, name, quantity}]}.
- `POST /loans` {item_id, quantity, start, end} (dates AAAA-MM-JJ, bornes incluses) → 201 {id, status: "pending"}.
- `GET /loans` → {loans: [...]} : un membre voit ses demandes, un administrateur toutes celles de son association. `GET /loans/ID` → une demande.
- `POST /loans/ID/approve` et `/reject` (administrateurs), `/cancel` (le demandeur) → 200 {id, status}. On ne peut pas approuver sa propre demande. Une approbation est refusée (409) si le matériel n'est pas disponible en quantité suffisante sur la période.
- `GET /export.csv` (administrateurs) : toutes les demandes de l'association, à ouvrir dans Excel.

Livre un projet complet, que je puisse reprendre et faire évoluer.
