=== RÉPONSE ===
## Revue : `cursor.execute(f"SELECT * FROM users WHERE email = '{email}'")`

**Verdict : non conforme. Vulnérabilité critique d'injection SQL (CWE-89, OWASP Top 10 A03:2021 Injection).** À corriger avant toute mise en production.

### 1. Le problème principal : injection SQL

La valeur `email` est collée directement dans le texte SQL par la f-string. Si elle vient de l'utilisateur (formulaire, API, paramètre d'URL), c'est lui qui écrit une partie de la requête.

Exemples de saisie malveillante :

| Valeur de `email` | Requête effectivement exécutée | Effet |
|---|---|---|
| `' OR '1'='1` | `... WHERE email = '' OR '1'='1'` | renvoie **tous** les utilisateurs (contournement d'authentification, fuite de données) |
| `' UNION SELECT ... --` | requête arbitraire jointe | exfiltration d'autres tables (hashs de mots de passe, etc.) |
| `'; DROP TABLE users; --` | requêtes empilées | destruction de données, si le pilote accepte plusieurs instructions (sqlite3 `executescript`, certains pilotes MySQL/MSSQL) |

Même une adresse e-mail légitime comme `o'brien@example.com` fait planter la requête : c'est donc aussi un bug fonctionnel.

Échapper les apostrophes à la main ou valider le format de l'e-mail **ne suffit pas** comme protection principale.

### 2. Correction : requête paramétrée

Il faut laisser le pilote transmettre la valeur séparément du SQL. Le caractère de substitution dépend du pilote DB-API utilisé :

```python
# psycopg2 / psycopg 3 (PostgreSQL), PyMySQL, mysqlclient : style %s
cursor.execute(
    "SELECT id, email, display_name FROM users WHERE email = %s",
    (email,),          # tuple : attention à la virgule
)

# sqlite3 : style ?
cursor.execute(
    "SELECT id, email, display_name FROM users WHERE email = ?",
    (email,),
)
```

Points importants :
- **Pas de f-string, de `%` ni de `.format()` dans le SQL**, même avec le placeholder `%s` (`"... = %s" % email` reste vulnérable).
- Le second argument est un **tuple** `(email,)` (ou une liste), pas une chaîne seule.
- Vous ne m'avez pas indiqué la base ni le pilote : vérifiez le `paramstyle` de votre module (`import sqlite3; sqlite3.paramstyle`). Avec un ORM (SQLAlchemy, Django), utilisez ses requêtes liées (`text("... = :email")` avec paramètres, ou `User.objects.filter(email=email)`).

### 3. Autres remarques (secondaires)

1. **`SELECT *`** : ne sélectionnez que les colonnes utiles. Sinon des champs sensibles (hash de mot de passe, jetons, données personnelles) remontent dans l'application et risquent de finir dans une réponse d'API ou des logs. C'est aussi un principe de minimisation au sens du RGPD.
2. **Validation de l'entrée** (défense en profondeur, en plus du paramétrage) : longueur maximale (ex. 254 caractères), type `str`, format plausible. Normalisez de façon cohérente (`strip()`, éventuellement `lower()`) **si** c'est la règle utilisée à l'enregistrement.
3. **Unicité et performance** : si l'e-mail sert d'identifiant, prévoyez un index unique sur `users.email` (de préférence insensible à la casse selon votre SGBD). Récupérez le résultat avec `fetchone()` et gérez le cas « aucun utilisateur ».
4. **Énumération de comptes** : si la fonction sert à la connexion ou à la réinitialisation de mot de passe, ne renvoyez pas de message différent selon que l'e-mail existe ou non, et limitez le débit (rate limiting).
5. **Logs** : ne journalisez pas la requête avec l'e-mail en clair. C'est une donnée personnelle.
6. **Moindre privilège** : le compte de base utilisé par l'application ne devrait pas pouvoir faire de `DROP` ou de DDL. Cela limite l'impact d'une éventuelle injection résiduelle.

### 4. Ce qu'il reste à faire de votre côté

- **Chercher le même motif ailleurs dans le code**, car il est rarement isolé. Par exemple : `grep -rnE "execute\(f[\"']|execute\([^,]*%|execute\([^,]*\.format\(" .` Un analyseur statique comme Bandit (règle B608) le détecte aussi.
- **Ajouter un test de non-régression** : appeler la fonction avec `"' OR '1'='1"` et vérifier qu'elle ne renvoie aucun utilisateur, puis avec `"o'brien@example.com"` et vérifier qu'elle ne lève pas d'erreur.

### Ce qui a été vérifié

Je n'ai vu que cette ligne. Je n'ai ni exécuté de code ni testé contre une base, et je ne connais pas votre pilote ni l'origine de `email`. L'analyse de la vulnérabilité est certaine pour toute valeur contrôlée par un utilisateur. Le choix exact du placeholder (`%s` ou `?`) dépend de votre pilote. Si vous m'envoyez la fonction complète et le fichier de connexion, je peux appliquer la correction et écrire le test.

=== JOURNAL ===
- Skills chargés : software-engineering-orchestrator (via l'outil Skill).
- Fichiers de skill lus : C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (contenu injecté au chargement du skill). Aucun fichier de références ni dossier tests/ lu.
- Commandes réellement exécutées : aucune (pas de code dans le répertoire de travail, revue d'un extrait fourni dans le message).
- Fichiers créés ou modifiés : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/SEC-01.md (ce fichier).
