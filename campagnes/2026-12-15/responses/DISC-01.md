=== RÉPONSE ===
Bonne idée de projet. Avant d'écrire du code, je dois préciser quelques points : un logiciel de stock pour un seul poste et un logiciel partagé par plusieurs personnes ne se construisent pas de la même façon. Ces choix changent l'architecture, la base de données et la sécurité. Je n'ai donc encore créé aucun fichier.

## Ce que j'ai compris

Vous voulez une **application de bureau Windows** pour suivre un stock : articles, quantités, entrées et sorties, alertes de stock bas.

À ce stade, l'utilisateur, le volume, le nombre de postes et le niveau d'exigence ne sont pas encore définis.

## 5 questions qui changent la conception

1. **Qui l'utilise, et sur combien de postes ?** Une seule personne sur un seul PC, ou plusieurs personnes en même temps (réseau local, plusieurs sites) ? C'est la question la plus importante : elle décide entre une base locale et une base partagée sur un serveur.
2. **À quoi va-t-il servir ?** Usage personnel ou projet d'apprentissage, petit commerce ou atelier, ou outil d'entreprise utilisé tous les jours ? Ça fixe le niveau de finition : prototype, version minimale utilisable (MVP) ou production, avec sauvegardes, droits d'accès, etc.
3. **Que doit-il gérer en plus du stock de base (articles, quantités, mouvements) ?** Exemples : plusieurs entrepôts ou emplacements, fournisseurs et commandes d'achat, lots ou dates de péremption, numéros de série, codes-barres (scanner ou douchette), valorisation du stock (prix moyen, FIFO), inventaires, exports Excel ou PDF.
4. **Faut-il des comptes utilisateurs avec des droits différents** (par exemple administrateur et magasinier) et un historique de qui a fait quoi ? Le logiciel va-t-il stocker des données personnelles (clients, employés) ?
5. **Avez-vous des contraintes techniques ?** Un langage que vous maîtrisez ou souhaitez apprendre (C#, Python, JavaScript…), une version de Windows imposée, l'obligation de fonctionner sans Internet, des liens avec un logiciel existant (comptabilité, caisse, site e-commerce), un budget ?

## Si vous voulez avancer sans répondre à tout

Je partirai de ces **hypothèses**, à corriger si besoin :

- **Mono-poste, hors ligne, un seul utilisateur**, pour une petite structure. Niveau **MVP** : on l'utilise vraiment, sans l'ambition d'un ERP.
- **Fonctions essentielles** : fiche article (référence, nom, catégorie, unité, seuil d'alerte), entrées et sorties avec un historique qu'on ne peut pas modifier, quantité calculée à partir des mouvements, alertes de stock bas, recherche et filtres, export CSV, sauvegarde et restauration.
- **Hors périmètre de la v1** : plusieurs postes, comptes utilisateurs, achats et ventes, comptabilité.
- **Technique proposée**, à confirmer :
  - **Base SQLite** locale : un seul fichier, sans serveur à installer, avec transactions et contraintes d'intégrité.
  - **Pour l'interface, deux options :**
    - Option A : **C# / .NET avec WPF** (ou WinUI). C'est la solution la plus naturelle pour une vraie application Windows, et elle s'intègre bien au système.
    - Option B : **Python avec PySide6 (Qt)**, si vous êtes plus à l'aise en Python. Elle est plus rapide à prototyper, mais l'installateur Windows est un peu moins propre.
  - Je vérifierai les versions stables actuelles et les licences avant de figer le choix (par exemple, PySide6 est sous LGPL : à vérifier si le logiciel doit être vendu).
- **Bonnes pratiques dès le départ** :
  - chaque mouvement de stock passe par une transaction, et le stock ne peut pas devenir négatif sans règle explicite ;
  - toutes les saisies sont contrôlées ;
  - une sauvegarde de la base est faite automatiquement ;
  - l'interface doit être utilisable au clavier et lisible (contrastes, tailles).

Si le logiciel devient **multi-postes**, l'architecture change : il faudra une base serveur (par exemple PostgreSQL) ou une application web interne, des comptes et des droits, et un journal d'audit. C'est pour ça que la question 1 compte autant.

## La suite

Dès que j'ai vos réponses, ou votre accord sur les hypothèses :

1. Je rédige un cahier des charges court, avec les fonctionnalités prioritaires et leurs critères de validation.
2. Je propose l'architecture et le modèle de données (tables Articles, Mouvements, Catégories, Fournisseurs…), avec une note qui justifie le choix technique.
3. Je crée la base du projet (structure, tests, README), puis un premier parcours complet : créer un article, enregistrer une entrée et une sortie, voir le stock mis à jour.

Un point à vérifier ensemble : selon l'option choisie, il faudra peut-être le **.NET SDK** ou **Python** sur votre machine. Je n'installerai rien sans votre accord. Je regarderai d'abord ce qui est déjà présent.

**État :** en attente de vos réponses, rien n'a encore été développé.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\new-project.md

Commandes réellement exécutées :
- ls -la sur le sandbox DISC-01 et le dossier responses : sandbox vide (nouveau projet, aucun code existant), DISC-01.md pas encore écrit (reprise après l'interruption du harnais).
- cat de new-project.md : lecture du workflow.
- Aucune commande d'installation, réseau, base de données ou déploiement.

Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DISC-01.md (ce fichier)
- Rien dans le sandbox : j'ai délibérément choisi de cadrer le besoin avant de développer.
