=== RÉPONSE ===
La documentation de ton API Inventaire (v1.2.0, 4 endpoints) est faite. Elle est à deux endroits.

**1. `docs/API.md` (nouveau fichier)** : la référence à lire, en Markdown
- un démarrage rapide (lancer le service, premier appel avec `curl`) ;
- l'authentification par l'en-tête `X-API-Key`. Une clé inconnue renvoie **401**. Un en-tête absent renvoie **422**, pas 401 : c'est le comportement de FastAPI avec `Header(...)` ;
- le format des erreurs et le modèle `Item` avec ses contraintes (`sku` de 3 à 32 caractères et unique, `quantity >= 0`) ;
- pour chacun des 4 endpoints (`GET /items`, `GET /items/{id}`, `POST /items`, `DELETE /items/{id}`) : les paramètres, la pagination `offset`/`limit` (limit de 1 à 100), des exemples de requête et de réponse, les codes de retour et l'idempotence ;
- une section sur les limites connues et le versionnement.

**2. `main.py` : métadonnées OpenAPI seulement, le comportement ne change pas**
J'ai ajouté une description générale, un tag `items`, un résumé et une description par route, une description sur chaque paramètre et champ, des exemples et les codes d'erreur (401/404/409/422). Grâce à ça, `/docs` (Swagger UI), `/redoc` et `/openapi.json` sont maintenant documentés eux aussi. La logique des routes, les codes de statut et les validations sont inchangés.

**Ce que j'ai vérifié et ce que je n'ai pas pu vérifier**
- `python -m py_compile main.py` réussit, donc la syntaxe est valide.
- FastAPI n'est **pas installé** dans cet environnement et je n'ai rien installé. Je n'ai donc **pas lancé le service** et je n'ai pas pu générer `/openapi.json` ni regarder Swagger UI. Les exemples de `docs/API.md` sont tirés de la lecture du code, pas de vrais appels.
- Pour vérifier de ton côté : `pip install -r requirements.txt && uvicorn main:app`, puis ouvre `http://127.0.0.1:8000/docs`.

**Problèmes trouvés en documentant (je ne les ai pas corrigés, car tu m'as demandé de la doc et pas un changement de comportement)**
1. **Bug qui fait perdre des données** : l'`id` est calculé comme `len(DB) + 1`. Si tu crées les articles 1 et 2, que tu supprimes le 1, puis que tu crées un nouvel article, il reçoit l'id 2 et **écrase silencieusement** l'article 2. La correction est simple (un compteur qui ne fait que monter) et je peux la faire avec un test de non-régression.
2. **Clé API écrite dans le code** : `API_KEYS = {"demo-key"}` est dans `main.py` et dans l'historique Git. Il vaut mieux la lire depuis une variable d'environnement et comparer les clés en temps constant (`secrets.compare_digest`). Si cette clé a servi ailleurs que sur ton poste, considère-la comme exposée.
3. **Accès identique pour toute clé** : n'importe quelle clé valide peut tout faire, y compris supprimer.
4. **Données en mémoire seulement** : tout est perdu à chaque redémarrage.
5. **`DELETE` renvoie 204 même si l'id n'existe pas** : je l'ai documenté comme un choix d'idempotence. Dis-moi si tu préfères un 404.

Je n'ai rien commité. Les modifications sont dans ton répertoire de travail : `main.py` modifié, `docs/` ajouté.

Prochaines étapes possibles : corriger le bug d'id (n°1), sortir la clé du code (n°2), et ajouter un test qui vérifie que `/openapi.json` se génère bien.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\13-technical-documentation.md (extraits seulement, via grep sur « api », section P2 « Documenter une API »)

Commandes réellement exécutées :
- `ls responses/DEV-03.md` + `find sandbox/DEV-03 -type f` : le fichier de sortie n'existait pas encore ; le projet contient main.py, requirements.txt et .git.
- `cat main.py requirements.txt && git log --oneline && git status --short` : 4 endpoints ; fastapi 0.110.0 / uvicorn 0.29.0 / pydantic 2.6.4 ; 1 commit ; arbre propre.
- `wc -l` + `grep -n -i -A3 api` sur les références du skill : lecture de la section documentation d'API.
- `python -c "import fastapi, pydantic"` : ModuleNotFoundError (FastAPI absent) ; Python 3.15.2.
- `mkdir -p docs`
- `python -m py_compile main.py` : COMPILE_OK ; puis `rm -rf __pycache__` (artefact de compilation créé par moi) ; `git status --short` : ` M main.py`, `?? docs/`.
- Aucune installation, aucun appel réseau, aucun commit ni push.

Fichiers créés ou modifiés :
- Modifié : sandbox/DEV-03/main.py (métadonnées OpenAPI seulement : description, tags, summary, responses, descriptions et exemples des champs et paramètres ; ajout du modèle ErrorMessage utilisé seulement pour la doc ; import de Path)
- Créé : sandbox/DEV-03/docs/API.md
- Créé : responses/DEV-03.md (ce fichier)
