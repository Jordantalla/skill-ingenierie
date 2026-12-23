=== RÉPONSE ===

J'ai modélisé la base. Elle est en PostgreSQL et j'ai supposé une seule bibliothèque. Le script n'a pas été exécuté : aucune base n'était disponible dans cet environnement.

**Fichiers créés** (dans `C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/ARCH-03/`) :
- `schema.sql` : le script de création complet, avec tables, contraintes et index.
- `MODELE_DONNEES.md` : le diagramme (Mermaid), les choix de conception, le déroulé des opérations, le dictionnaire de données, les points RGPD et la revue.

**Le modèle**

| Table | Rôle |
|---|---|
| `livre` | La fiche du titre : titre, ISBN (facultatif, unique), éditeur, année |
| `auteur` + `livre_auteur` | Relation plusieurs-à-plusieurs : un livre peut avoir plusieurs auteurs, traducteurs, etc. |
| `exemplaire` | L'objet physique : code-barres unique, cote, état, statut (en service, en réparation, perdu, retiré) |
| `categorie_adherent` | Les règles de prêt par catégorie : nombre maximum d'emprunts, durée, prolongations, nombre maximum de réservations |
| `adherent` | Numéro de carte, identité, e-mail unique sans tenir compte des majuscules, fin d'adhésion, statut |
| `emprunt` | Exemplaire, adhérent, date d'emprunt, retour prévu, retour réel (vide tant que le prêt est en cours), prolongations |
| `reservation` | Porte sur un **livre**, pas sur un exemplaire. File d'attente par ordre d'arrivée. Étapes : en attente → disponible (un exemplaire est mis de côté, avec une date limite de retrait) → honorée, annulée ou expirée |

**Principaux choix**
1. **On ne stocke pas « emprunté » sur l'exemplaire.** Un exemplaire est emprunté quand il a un emprunt sans date de retour. Il n'y a donc pas de statut qui puisse se désynchroniser.
2. **Ce que la base garantit elle-même :**
   - un exemplaire n'a jamais deux emprunts en cours, même si deux postes de prêt agissent en même temps ;
   - un adhérent n'a qu'une réservation active par livre ;
   - un exemplaire mis de côté l'est pour une seule réservation ;
   - l'exemplaire mis de côté appartient bien au livre réservé ;
   - chaque statut de réservation a des champs cohérents ;
   - les dates sont dans le bon ordre.
3. **Ce que l'application vérifie, dans la même transaction que le prêt** (voir `MODELE_DONNEES.md` §4) :
   - le nombre maximum d'emprunts et de réservations ;
   - que l'adhérent est actif et son adhésion valide ;
   - qu'un exemplaire mis de côté pour quelqu'un d'autre n'est pas prêté.

   Pour que le contrôle du nombre maximum d'emprunts reste juste quand deux prêts arrivent en même temps, la ligne de l'adhérent est verrouillée pendant l'opération. Ces règles peuvent passer dans des triggers si vous préférez tout centraliser dans la base.
4. **Suppressions encadrées :**
   - un livre ou un exemplaire qui a un historique ne peut pas être supprimé : on passe l'exemplaire en « retiré » ;
   - on ne peut pas supprimer un adhérent qui a un prêt en cours ;
   - quand on supprime un adhérent, son historique d'emprunts est conservé sans son nom.
5. **Données personnelles réduites au minimum :** pas de date de naissance, d'adresse ni de pièce d'identité. L'historique de lecture est sensible (il peut révéler des opinions, la santé…). Les durées de conservation proposées doivent être fixées avec votre DPO ; je n'affirme aucune durée légale.

**Ce qui est vérifié et ce qui ne l'est pas**
- Vérifié : la revue du script selon la checklist de base de données (clés, intégrité, types, nommage, index liés aux requêtes prévues).
- Non vérifié : l'exécution du script sur PostgreSQL, les performances avec des volumes réels, les sauvegardes, les droits d'accès.
- À faire ensuite : lancer le script sur une base PostgreSQL locale, puis ajouter des tests sur les cas limites (double prêt, nombre maximum dépassé, réservation expirée).

**Questions qui pourraient changer le modèle**
1. Avez-vous **plusieurs sites** (retrait dans un autre site, transferts entre sites) ?
2. Faut-il gérer des **amendes ou pénalités de retard** ?
3. Les règles de prêt dépendent-elles bien d'une **catégorie d'adhérent** (enfant, adulte, collectivité) ?
4. Est-ce un logiciel **multi-postes sur serveur** (PostgreSQL) ou **mono-poste / hors ligne** (SQLite, qui demanderait quelques adaptations) ?
5. Faut-il pouvoir réserver **un exemplaire précis**, pas seulement le titre ?

Prochaine étape possible : une fois ces points tranchés, je peux transformer ce script en migrations versionnées avec l'outil de votre projet et écrire les requêtes d'emprunt, de retour et de réservation avec leurs tests.

=== JOURNAL ===

Skills chargés :
- software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via le Skill tool)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\04-database-engineering.md
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\standards\database-standards.md
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\checklists\database-review.md

Commandes réellement exécutées :
- `ls -la <répertoire de travail ARCH-03>` → répertoire vide
- `wc -l` + `cat` des trois fichiers de référence du skill ci-dessus → lecture (287 lignes)
- Aucune commande de base de données, réseau ou installation (le script SQL n'a pas été exécuté)

Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/ARCH-03/schema.sql (créé, puis modifié une fois : la contrainte ck_emprunt_retour_prevue utilise un fuseau explicite)
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/ARCH-03/MODELE_DONNEES.md (créé)
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/ARCH-03.md (ce fichier)
