=== RÉPONSE ===
Bonne question à se poser avant de toucher au code. Petit constat d'abord : le dossier de travail de cette session (`DISC-10`) est **vide** et ce n'est pas un dépôt Git. Je n'ai donc pas encore pu regarder le projet. Ce qui suit est la démarche que je te propose. Je l'appliquerai concrètement dès que j'aurai accès au code.

## L'ordre à suivre (le principe : sécuriser avant de faire évoluer)

**1. Récupérer les clés du projet. C'est l'urgence n°1, avant même le code.**
Avec un prestataire sortant, le plus gros risque n'est pas technique : c'est de dépendre de lui pour des accès. Vérifie que **toi** (ou ton organisation) es propriétaire ou administrateur de :
- le dépôt de code (GitHub/GitLab…), avec tout l'historique et les branches, pas seulement un zip ;
- l'hébergement et le cloud, le nom de domaine, le DNS, les certificats ;
- la base de données de production et ses **sauvegardes** ;
- les services tiers (email, paiement, stockage, analytics…), leurs contrats et leurs licences ;
- la CI/CD et les comptes de déploiement.

Demande au prestataire **où** sont gérés les secrets (le gestionnaire ou le service utilisé). Ne lui demande pas de t'envoyer les mots de passe par mail ou dans un document. Après son départ, prévois de **révoquer ses accès et de changer (faire tourner) les secrets partagés**.

**2. Faire l'inventaire.**
Pour chaque élément, note ce qui existe vraiment : la stack et ses versions (avec leurs dates de fin de support), les environnements (dev/test/prod), la façon dont le déploiement se fait réellement, et la documentation existante (est-elle à jour ?).

**3. Faire tourner le projet en local en suivant uniquement sa documentation.**
Note chaque écart : étape manquante, mauvaise version, variable d'environnement non documentée. Lance ensuite la suite de tests, s'il y en a. Son résultat te sert d'**état de référence**, pour savoir ensuite si c'est toi qui as cassé quelque chose.

**4. Comprendre le système.**
Il faut une carte simple des composants et des flux, les parcours métier critiques lus de bout en bout, et les zones qui changent le plus souvent (`git log`), qui sont souvent les plus fragiles.

**5. Faire un audit flash des risques.**
Points à regarder :
- secrets écrits en clair dans le code ;
- dépendances vulnérables ou abandonnées ;
- sauvegardes : existent-elles, et une **restauration** a-t-elle déjà été testée ?
- absence de tests ;
- savoir concentré sur une seule personne (le prestataire) ;
- composants en fin de support.

À ce stade, considère le code repris comme **non fiable**. Regarde les scripts, les hooks et les dépendances avant de les lancer aveuglément.

**6. Établir un plan de reprise, dans cet ordre de priorité :**
1. sécuriser l'exploitation : accès, sauvegardes, déploiement reproductible ;
2. corriger les failles de sécurité critiques ;
3. écrire une documentation minimale (README vérifié, procédure de déploiement) ;
4. ajouter des tests qui protègent les parcours critiques ;
5. seulement ensuite, les évolutions.

Un conseil : évite de lancer une refonte dans les premières semaines. Il faut d'abord comprendre pourquoi le code est comme il est.

## Ce dont j'ai besoin pour démarrer concrètement

1. **Où est le code ?** Donne-moi le chemin local, ou clone le dépôt dans ce dossier. Je peux faire l'inventaire et l'audit flash directement dessus : stack, versions, dépendances, secrets éventuels, tests, historique Git. Je ne modifierai rien sans ton accord.
2. **Le prestataire est-il encore joignable ?** Si oui, c'est le moment de lui demander un dossier de passation. Je peux te préparer la liste précise des éléments à exiger : accès, architecture, procédure de déploiement, sauvegardes, bugs connus, contrats tiers.
3. **L'application est-elle en production avec de vrais utilisateurs ?** Est-ce qu'elle traite des données personnelles ? Cela change les priorités (continuité de service, RGPD).
4. **Quel est ton objectif à court terme ?** Simple maintenance, nouvelle fonctionnalité attendue, ou doute sur la qualité du travail livré ? Je ne cadrerai pas l'audit de la même façon selon la réponse.

Envoie-moi le dépôt et les réponses à ces questions, je commencerai par l'inventaire et l'état des lieux.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (via chargement du skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\project-handover.md

Commandes réellement exécutées :
- `ls -la && git status && find . -type f` dans le dossier sandbox/DISC-10 : dossier vide, pas un dépôt Git (« fatal: not a git repository »).
- `mkdir -p .../responses` puis écriture de ce fichier via un heredoc.

Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DISC-10.md (créé)
