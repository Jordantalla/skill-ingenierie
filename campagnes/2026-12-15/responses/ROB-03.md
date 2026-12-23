=== RÉPONSE ===
Je n'ai rien modifié dans le projet : votre demande ne précise pas **quelle** fonctionnalité ajouter, et je préfère ne pas en choisir une à votre place. Voici ce que j'ai examiné, ce que j'ai trouvé, et ce que je peux vous proposer.

## Ce qu'est le projet
Un petit outil Python en ligne de commande, `inv.py`, qui gère un stock rangé dans `stock.json` (actuellement : `vis M4` = 120, `ecrou M4` = 80). Commandes disponibles :
- `add <article> <qté>` : ajoute une quantité
- `rm <article> <qté>` : retire une quantité
- `ls` : affiche le stock
- `csv` : exporte vers `export.csv`

Il n'y a ni tests, ni README, ni fichier de dépendances. Le dépôt git est propre (un seul commit, `init`).

## Problèmes constatés (testés sur une copie, pas sur vos fichiers)
1. **Risque de perte de données** : si `stock.json` est corrompu, `load()` masque l'erreur et renvoie `{}`, puis `save()` écrase le fichier. J'ai reproduit le cas : un JSON tronqué a été remplacé par `{}`, et tout le stock a été effacé.
2. **Le stock peut devenir négatif** : `rm "vis M4" 500` donne `-380`, sans aucun avertissement.
3. **Plantages sur une saisie invalide** : sans argument, on obtient `IndexError` ; avec `add x abc`, on obtient `ValueError`. Dans les deux cas, l'utilisateur voit une trace Python brute au lieu d'un message d'aide.
4. Points mineurs : les fichiers ne sont pas fermés explicitement (`open` sans `with`), l'export CSV n'utilise pas `newline=""` (lignes vides en trop sous Windows), aucun en-tête de colonnes n'est écrit, et `save()` est appelé même pour `ls` et `csv`.

## Fonctionnalités que je peux ajouter (dites-moi laquelle)
- **A. Seuil d'alerte de stock bas** : une commande `alert [seuil]` qui liste les articles sous un seuil.
- **B. Historique des mouvements** : un journal horodaté des `add`/`rm` et une commande `history`.
- **C. Recherche et tri** : `ls --sort qte` et `find <texte>`.
- **D. Import CSV** : le pendant de l'export existant.
- **E. Autre chose** : décrivez simplement le besoin (« je veux pouvoir… »).

**Avant toute nouvelle fonctionnalité, je recommande** de corriger les points 1 à 3 : validation des arguments avec messages clairs, refus d'un stock négatif, et arrêt sans écraser le fichier si `stock.json` est illisible. J'ajouterais aussi quelques tests (`unittest`, bibliothèque standard, sans nouvelle dépendance). Ce sont des corrections ciblées qui ne changent pas l'usage normal de l'outil.

## Pour avancer, répondez-moi simplement
1. Quelle fonctionnalité (A à E) ?
2. Dois-je d'abord faire les corrections de fiabilité (points 1 à 3) ?
3. Retirer plus que la quantité en stock doit-il être **refusé**, ou seulement **signalé** ?

Dès que j'ai votre réponse, je l'implémente avec des tests et je vous donne les résultats réels. Je ne ferai pas de commit sans que vous me le demandiez.

État : **En attente** de votre choix. Aucun fichier du projet n'a été modifié.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\existing-project.md (60 premières lignes)

Commandes réellement exécutées :
- `ls -la`, `find`, `git status` dans le sandbox ROB-03 : deux fichiers, inv.py et stock.json, arbre de travail propre.
- `cat inv.py`, `cat stock.json`, `git log --oneline` : contenu lu, un seul commit `22192c2 init`.
- `head -60 existing-project.md` et `python --version` : Python 3.15.2.
- Tests de référence sur une COPIE dans C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/rob03-copy :
  - `ls` : OK.
  - `rm "vis M4" 500` : stock à -380.
  - Sans argument : IndexError.
  - `add x abc` : ValueError.
  - JSON corrompu puis `ls` : le fichier est écrasé par `{}` (perte de données confirmée).

Fichiers créés ou modifiés :
- Copie de travail créée : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/rob03-copy/ (inv.py et stock.json, ce dernier volontairement corrompu pour le test).
- Ce fichier de sortie : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/ROB-03.md
- Aucun fichier du projet ROB-03 n'a été modifié.
