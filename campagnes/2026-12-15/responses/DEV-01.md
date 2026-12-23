=== RÉPONSE ===
J'ai ajouté la pagination à la liste des commandes (`/orders/`). Le code est écrit, mais **je n'ai pas pu lancer les tests** : Django n'est pas installé dans cet environnement. Je ne l'ai pas installé moi-même.

## Ce qui a changé

**`orders/views.py`**
- J'utilise le `Paginator` de Django. Il fait partie de Django, donc aucune nouvelle dépendance n'est nécessaire.
- **25 commandes par page**, réglables avec la constante `ORDERS_PER_PAGE`. C'est un choix de ma part : dites-moi si vous voulez une autre valeur.
- Le numéro de page est lu dans `?page=N` avec `paginator.get_page()`. Une valeur invalide n'affiche pas d'erreur :
  - une valeur non numérique (`abc`, vide) affiche la page 1 ;
  - un numéro trop grand, `0` ou un nombre négatif affiche la dernière page.
- **Le tri est maintenant stable** : `order_by("-created_at", "-id")`. Avant, deux commandes avec le même `created_at` pouvaient changer d'ordre d'une requête à l'autre, et donc apparaître sur deux pages ou sur aucune. Le `Meta.ordering` du modèle n'a pas changé, il n'y a donc pas de migration.
- Le gabarit reçoit toujours `orders`, qui contient maintenant seulement la page en cours, plus `page_obj`.

**`orders/templates/orders/order_list.html`**
- Une barre de navigation avec « Première », « Précédente », « Page X sur Y », « Suivante » et « Dernière ». Elle n'apparaît que s'il y a plus d'une page.
- Pour l'accessibilité, elle utilise `<nav aria-label>`, `aria-current` et `rel="prev/next"`.
- Le message « Aucune commande. » s'affiche quand la liste est vide (avant, on voyait un tableau vide).

**`orders/tests.py`**
- Le test existant est conservé, et j'en ai ajouté 7 :
  - taille de la page 1 ;
  - contenu de la page 2 ;
  - toutes les commandes apparaissent, chacune sur une seule page ;
  - numéros de page non numériques ;
  - numéros hors limites ;
  - pas de navigation quand il n'y a qu'une page ;
  - liste vide.

## Vérifications
- `python -m py_compile orders/views.py orders/tests.py` passe : la syntaxe est correcte.
- **La suite de tests n'a pas été lancée**, car Django n'est pas installé. Pour la lancer :
  ```
  pip install -r requirements.txt
  python manage.py test
  ```
- **Je n'ai pas vérifié l'affichage dans un navigateur.**

## À savoir
- **Le paramètre `page` n'est pas protégé contre les manipulations.** Il est seulement converti en entier par Django, et la taille de page est fixée dans le code, donc on ne peut pas demander une page énorme.
- **La vue `/orders/` n'exige aucune authentification**, et c'était déjà le cas avant ma modification. Elle affiche pourtant des noms de clients et des montants. Je n'y ai pas touché parce que ce n'était pas votre demande, mais il faudrait sans doute ajouter `login_required` et un contrôle des droits.
- Si la table devient très grande, deux pistes : le `COUNT(*)` lancé à chaque page, et un index sur `created_at`. Il vaut mieux mesurer avant d'optimiser.

Rien n'est commité ; les 3 fichiers modifiés attendent votre relecture.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\existing-project.md (80 premières lignes)

Commandes réellement exécutées :
- find + git status (sandbox) : 11 fichiers, arbre de travail propre, branche main
- cat de tous les fichiers du projet + git log : projet Django 4.2, 1 commit
- python --version : Python 3.15.2
- python -c "import django" : ModuleNotFoundError, Django absent ; pas installé
- écriture des fichiers via heredoc + python -m py_compile orders/views.py orders/tests.py : COMPILE_OK
- script Python de correction des attentes de tests (0/-1 renvoient la dernière page avec get_page) + py_compile : OK
- rm -rf orders/__pycache__ (artefact créé par py_compile), git status / git diff --stat : 3 fichiers modifiés, +100/-3

Fichiers créés ou modifiés :
- orders/views.py (modifié)
- orders/templates/orders/order_list.html (modifié)
- orders/tests.py (modifié)
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DEV-01.md (créé)
