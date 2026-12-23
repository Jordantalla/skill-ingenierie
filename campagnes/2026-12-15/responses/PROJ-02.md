=== RÉPONSE ===
Bonne base de départ. Avant d'écrire du code, j'ai cadré le projet. J'ai rédigé une note de cadrage (brouillon v0.1) : `docs/00-note-de-cadrage.md`.

## Ce que j'ai compris
Une application web interne. Les employés y demandent du matériel et leur manager valide ou refuse. Il y a environ 300 utilisateurs, avec une connexion par SSO Microsoft (Entra ID, en OIDC).

Je pars sur un **MVP utilisé en interne**, avec de vraies exigences : sécurité, sauvegardes, tests des parcours critiques. Ce n'est pas un simple prototype. Dites-moi si ce n'est pas le cas.

## Proposition de périmètre MVP
- **Rôles :**
  - employé : crée et suit ses demandes ;
  - manager : valide ou refuse pour ses subordonnés directs ;
  - traitant IT/achats : marque une demande commandée puis livrée ;
  - admin : gère le catalogue et les rôles.
- **Parcours :** brouillon → soumise → validée / refusée (motif obligatoire) → commandée → livrée, ou annulée. Chaque étape est horodatée dans un journal d'audit.
- **Contrôle d'accès vérifié côté serveur :**
  - un employé ne voit que ses demandes ;
  - un manager ne voit que celles de son équipe ;
  - un manager ne peut pas valider sa propre demande.
- **Plus tard (hors MVP) :** validation à plusieurs niveaux selon le montant, gestion de stock, intégration ERP ou ticketing.

## Architecture pressentie
Un **monolithe modulaire simple** : une application web et une base relationnelle (PostgreSQL ou SQL Server, selon ce que vous utilisez déjà). Pour 300 utilisateurs, des microservices ou Kubernetes ne se justifient pas.

- **Connexion :** bibliothèque officielle Microsoft (MSAL / Microsoft.Identity.Web), application limitée à votre seul tenant.
- **Rôles :** app roles Entra ID.
- **Lien manager :** lu dans l'attribut `manager` de l'annuaire, via Microsoft Graph.

## 5 questions qui changent la conception
1. **Après la validation du manager, qui traite la demande ?** (IT, achats, services généraux). Faut-il une seconde validation au-delà d'un certain montant ?
2. **Le matériel vient-il d'un catalogue fermé, ou d'une saisie libre ?** Faut-il gérer des prix ou des budgets ?
3. **L'attribut « manager » est-il bien renseigné dans Entra ID pour tout le monde ?** C'est le risque principal : sans lui, des demandes restent bloquées ou partent chez la mauvaise personne.
4. **L'hébergement est-il imposé ?** (Azure, sur site). Quelle stack l'équipe qui maintiendra l'application maîtrise-t-elle ? (.NET, Node/TypeScript, Python…)
5. **Quelles notifications voulez-vous ?** (e-mail, Teams). Avez-vous une échéance ou un budget ?

Sans réponse de votre part, j'avance avec les hypothèses de la section 7 de la note :
- un seul rôle traitant ;
- un catalogue avec une option « autre » ;
- un hébergement Azure ;
- des notifications par e-mail en option.

## Points de vigilance
- **Données personnelles de salariés** (nom, e-mail, hiérarchie, justifications). Il faut une entrée au registre des traitements, informer les salariés et fixer une durée de conservation. Une AIPD ne semble a priori pas nécessaire, mais c'est à confirmer avec votre DPO. Ce n'est pas un avis juridique.
- **Secrets** (identifiants de l'application Entra ID, base de données) : jamais dans le code. Il faut des variables d'environnement ou un Key Vault.
- **Coûts et actions côté tenant :** je ne crée aucune ressource cloud et ne fais aucun enregistrement d'application dans Entra ID sans votre accord. L'enregistrement de l'application doit être fait ou validé par un administrateur de votre tenant.

## État
- **Terminé :** la phase de cadrage, en brouillon.
- **Pas encore commencé :** le code. Aucune commande, installation ou test n'a été lancé.

**Suite proposée :**
1. Vos réponses.
2. La spécification des exigences et les ADR (stack, hébergement).
3. Un modèle de menace léger et le modèle de données.
4. Le socle technique, puis un premier parcours de bout en bout : « créer une demande → validation manager », avec le SSO.

=== JOURNAL ===
- Skills chargés : software-engineering-orchestrator
- Fichiers de skill lus :
  - C:/Users/mukam/.claude/skills/software-engineering-orchestrator/SKILL.md (via chargement du skill)
  - C:/Users/mukam/.claude/skills/software-engineering-orchestrator/references/workflows/new-project.md (intégral)
  - C:/Users/mukam/.claude/skills/software-engineering-orchestrator/references/07-cybersecurity-engineering.md (extraits via grep : OIDC/SSO/autorisation)
  - C:/Users/mukam/.claude/skills/software-engineering-orchestrator/references/08-compliance-and-privacy.md (extraits via grep : registre/AIPD/DPO/conservation)
  - C:/Users/mukam/.claude/skills/software-engineering-orchestrator/assets/templates/project-charter.md (40 premières lignes)
- Commandes réellement exécutées :
  - `ls -la` du répertoire de travail → dossier vide ; `ls` du dossier responses → fichiers d'autres cas présents (non lus)
  - `cat`/`wc -l`/`grep`/`head` sur les fichiers de skill ci-dessus → contenu lu
- Fichiers créés ou modifiés :
  - créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/PROJ-02/docs/00-note-de-cadrage.md
  - créé : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/PROJ-02.md
