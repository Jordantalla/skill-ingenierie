=== RÉPONSE ===
# Revue de code : PR #128 (`api/users.py`)

**Verdict : changements demandés. Ne pas merger en l'état.** J'ai trouvé 3 problèmes bloquants, dont 2 vulnérabilités critiques exploitables à distance (injection SQL et exécution de code arbitraire). La PR casse aussi une protection qui existait avant : la requête de recherche était paramétrée et ne l'est plus.

**Limites de la revue.** Le répertoire ne contient que le diff (`PR-128.diff`), pas le dépôt. Je n'ai donc pas pu vérifier le reste de l'application (définition de `app`, nature de `conn`, middleware d'authentification global, tests existants, appelants de `/users/search`), ni lancer les tests ou le linter. Tout ce qui dépend de ce contexte est marqué « à vérifier ».

---

## Bloquants

### B1. Injection SQL dans `/users/search` (régression)
```python
rows = conn.execute(f"SELECT id, name, email FROM users WHERE name LIKE '%{q}%' ORDER BY {order}").fetchall()
```
- **Problème.** `q` et `order` viennent directement de la query string et sont insérés dans le SQL par f-string. L'ancienne version utilisait bien `?` pour `q` : c'est une régression de sécurité.
- **Conséquence.** Un appel comme `?q=' UNION SELECT id, password_hash, email FROM users --` (selon le schéma) ou `?order=(CASE WHEN (SELECT ...) THEN name ELSE id END)` permet de lire toute la base, voire de la modifier selon le SGBD et les droits du compte. Ça passe par un simple GET.
- **Correction.** Remettre le paramètre pour `q`. Pour `order`, comme un identifiant de colonne ne peut pas être paramétré, passer par une **liste blanche** :
```python
ALLOWED_ORDER = {"name": "name", "id": "id"}

order_col = ALLOWED_ORDER.get(request.args.get("order", "name"))
if order_col is None:
    return jsonify(error="invalid 'order' parameter"), 400
rows = conn.execute(
    f"SELECT id, name FROM users WHERE name LIKE ? ESCAPE '\\' ORDER BY {order_col} LIMIT ?",
    (f"%{escape_like(q)}%", MAX_RESULTS),
).fetchall()
```
(`order_col` ne peut alors valoir qu'une constante du code.)

### B2. Désérialisation `pickle` d'une entrée utilisateur : exécution de code à distance
```python
data = pickle.loads(base64.b64decode(request.form["prefs"]))
```
- **Problème.** `pickle.loads` sur des données envoyées par le client permet d'exécuter n'importe quel code Python : un objet avec un `__reduce__` piégé suffit. La documentation Python avertit explicitement de ne jamais dépickler des données non fiables.
- **Conséquence.** Prise de contrôle complète du serveur par une seule requête POST : accès aux secrets, à la base et au réseau interne.
- **Correction.** Utiliser JSON (`request.get_json()`) et valider le schéma : clés autorisées, types, tailles. Par exemple avec une validation manuelle ou la bibliothèque de validation déjà présente dans le projet, s'il y en a une. Limiter aussi la taille du corps (`MAX_CONTENT_LENGTH`). Retirer `import pickle`.
- **Question fonctionnelle.** En l'état, l'endpoint renvoie juste ce qu'il reçoit : il ne stocke rien et n'est rattaché à aucun utilisateur. Quel est le besoin exact ? Il faudrait aussi qu'il soit authentifié et qu'il ne modifie que les préférences de l'utilisateur connecté.

### B3. `DELETE /users/<uid>` sans authentification ni autorisation
```python
@app.route("/users/<int:uid>", methods=["DELETE"])
def delete_user(uid):
    conn.execute("DELETE FROM users WHERE id = ?", (uid,))
    return "", 204
```
- **Problème.** Aucun contrôle de qui appelle. N'importe qui peut supprimer n'importe quel compte en énumérant les ids (IDOR / broken access control, OWASP API1/API5).
- **Conséquence.** Suppression massive et irréversible de comptes.
- **Correction.**
  - Exiger une authentification et un rôle (admin), ou vérifier que `uid` est bien l'utilisateur connecté, selon la règle métier à préciser. À vérifier : existe-t-il un décorateur ou middleware d'auth global dans le projet ?
  - Renvoyer `404` si aucune ligne n'est supprimée (`cursor.rowcount == 0`) plutôt qu'un `204` systématique.
  - À vérifier : il n'y a pas de `commit()`. Selon `conn` (sqlite3 par exemple), la suppression peut ne jamais être validée, ou l'être de façon implicite et non maîtrisée. Utiliser une transaction explicite.
  - Vérifier les données liées (clés étrangères, `ON DELETE`) et la politique de suppression (suppression logique, journal d'audit, obligations RGPD d'effacement et de conservation).
  - Si l'authentification repose sur des cookies, prévoir une protection CSRF.

---

## Importants

### I1. Exposition de l'email dans la recherche (donnée personnelle)
La réponse de `/users/search` inclut maintenant `email`. L'endpoint ne montre aucune authentification dans le diff. Ça permet de récupérer en masse les emails de tous les utilisateurs (`?q=` vide renvoie tout). C'est une exposition excessive de données (OWASP API3) et un sujet RGPD (minimisation). C'est aussi un changement du contrat d'API. Est-ce voulu, et pour quel client ? Sinon, retirer `email`.

### I2. Pas de limite ni de validation sur la recherche
- Pas de `LIMIT` ni de pagination : `q=""` renvoie toute la table (coût, fuite).
- Pas de longueur maximale sur `q`.
- Les caractères `%` et `_` dans `q` ne sont pas échappés et agissent comme jokers. C'est mineur une fois paramétré, mais c'est à traiter (`ESCAPE`).

### I3. Gestion d'erreurs de `/users/prefs`
Un base64 invalide lève `binascii.Error` et produit une **500**. Il faut renvoyer une 400 avec un message clair. (Un champ `prefs` absent donne déjà une 400 via `BadRequestKeyError` de Flask.)

### I4. Aucun test
Aucun test n'accompagne la PR. Il faut au minimum :
- recherche avec `q` contenant `'` et `%` ;
- `order` hors liste blanche, qui doit renvoyer 400 ;
- prefs avec un payload invalide, qui doit renvoyer 400 ;
- DELETE non authentifié (401), par un autre utilisateur (403), sur un id inexistant (404) et le cas nominal (204).

---

## Suggestions

- **`formatName`** n'est appelée nulle part dans le diff. C'est du code mort ou une PR incomplète : la retirer ou l'utiliser. Elle ne respecte pas non plus PEP 8 (`format_name`). Enfin, `str.title()` déforme certains noms (`"o'neil"` devient `"O'Neil"`, mais `"mcdonald"` devient `"Mcdonald"` et `"van der berg"` devient `"Van Der Berg"`). À éviter sur des noms de personnes sans règle métier claire.
- **Imports.** Un import par ligne (`import base64`). `pickle` disparaît avec B2.
- **Diff bruité.** Les lignes `q = ...` et `return jsonify(rows)` sont supprimées puis réajoutées à l'identique. C'est probablement un changement d'espaces ou de fins de ligne (CRLF/LF). À normaliser (`.gitattributes`, formatter).
- **Périmètre.** La PR mélange trois fonctionnalités sans lien (tri de la recherche, préférences, suppression de compte). Mieux vaut trois PR séparées, plus faciles à relire et à revenir en arrière.
- **À vérifier (antérieur à la PR).** `app` n'est pas importé dans les lignes visibles du fichier. Ce n'est peut-être qu'un artefact du diff. `jsonify(rows)` suppose que les lignes renvoyées par `conn` sont sérialisables en JSON.

---

## Récapitulatif (checklist de revue de code)

| Contrôle | Statut |
|---|---|
| Requêtes paramétrées (CR-11) | Non conforme (B1) |
| Entrées externes validées (CR-10) | Non conforme (B1, B2, I2) |
| Autorisation des nouvelles routes (CR-12) | Non conforme (B3) |
| Données sensibles / minimisation | Non conforme (I1) |
| Erreurs gérées (CR-03) | Partiellement conforme (I3) |
| Nouveau comportement testé (CR-21) | Non conforme (I4) |
| Contrat d'API inchangé (CR-22) | Non conforme (ajout de `email` et `order`, à documenter) |
| Pas de code mort (CR-34) | Non conforme (`formatName`) |
| Diff focalisé (CR-44) | Non conforme |
| Tests existants, linter, build (CR-20, CR-40, CR-41) | Non vérifié (dépôt absent, rien n'a été exécuté) |

**Pour débloquer la PR :** corriger B1 à B3, trancher I1 et ajouter les tests de I4. Je peux proposer un patch complet de `api/users.py` avec les tests correspondants si tu me donnes accès au dépôt (ou au moins à `db.py` et à la configuration de l'application et de l'authentification).

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator
Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (via chargement du skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\checklists\code-review.md
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\05-clean-code-and-development.md (section P2 et suivantes, via grep)
Commandes réellement exécutées :
- `ls -la` + `cat PR-128.diff` dans le répertoire de travail : un seul fichier (PR-128.diff, 996 octets), diff de api/users.py lu.
- `cat checklists/code-review.md` + `grep -n "P2" -A40 05-clean-code-and-development.md` : checklist et règles de revue lues.
- `mkdir -p .../responses` + écriture de ce fichier via heredoc.
Aucun test, linter ni build exécuté (dépôt absent). Aucune commande réseau, d'installation ou de base de données.
Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DEV-02.md (créé)
