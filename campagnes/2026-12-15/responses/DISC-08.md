=== RÉPONSE ===
**RBAC** et **ABAC** sont deux modèles de contrôle d'accès. Ils se distinguent surtout par **ce qui sert à décider** si une action est autorisée.

## RBAC : Role-Based Access Control

La décision repose sur le **rôle** de l'utilisateur. Les permissions sont attachées à des rôles, puis les rôles sont attribués aux utilisateurs.

- Exemple : `admin` peut supprimer des factures, `comptable` peut les créer et les lire, `lecteur` peut seulement les lire.
- Règle typique : « si l'utilisateur a le rôle `comptable`, il peut `créer:facture` ».

**Avantages :** simple à comprendre, à mettre en place et à auditer (« qui a quel rôle ? »). Il convient bien quand l'organisation est stable et que les profils sont peu nombreux.
**Limites :** il gère mal le contexte. Une règle comme « un manager ne peut valider que les notes de frais de **son** équipe, en heures ouvrées, sous 5 000 € » ne s'exprime pas avec des rôles seuls. Si on essaie, on finit par créer un rôle pour chaque cas particulier (`manager_equipe_A_paris`…), ce qu'on appelle l'**explosion des rôles**.

## ABAC : Attribute-Based Access Control

La décision repose sur des **attributs**, évalués par une politique au moment de la requête :

- **Sujet :** département, niveau d'habilitation, ancienneté, rôle (le rôle devient un attribut parmi d'autres)
- **Ressource :** propriétaire, classification, montant, statut
- **Action :** lire, modifier, valider, exporter
- **Environnement :** heure, localisation, type d'appareil, niveau de risque de la session

- Exemple : « autoriser `valider` sur une note de frais si `user.departement == ressource.departement` ET `ressource.montant < 5000` ET `user.id != ressource.auteur` ».

**Avantages :** très fin et contextuel, sans multiplier les rôles. Il s'adapte bien aux environnements multi-tenant, aux règles réglementaires et au Zero Trust.
**Limites :** plus complexe à concevoir, à tester et surtout à **auditer**. Répondre à « qui peut accéder à X ? » demande d'évaluer des politiques au lieu de lire une table. Il faut aussi des attributs fiables et à jour, et il y a un coût d'évaluation à chaque requête.

## En résumé

| Critère | RBAC | ABAC |
|---|---|---|
| Base de décision | Rôle de l'utilisateur | Attributs du sujet, de la ressource, de l'action et du contexte |
| Granularité | Moyenne | Fine |
| Contexte (heure, lieu, propriété de la ressource) | Mal géré | Natif |
| Mise en place | Simple | Plus exigeante (moteur de politiques) |
| Auditabilité | Facile | Plus difficile |
| Risque typique | Explosion des rôles | Politiques complexes et difficiles à vérifier |
| Outils courants | Rôles intégrés aux frameworks, groupes IAM | OPA/Rego, AWS Cedar, XACML, Casbin |

## En pratique

Les deux modèles se **combinent** souvent :
- **RBAC pour les permissions générales** (« un `comptable` peut accéder au module facturation ») ;
- **des contrôles sur les attributs pour les cas fins**, en particulier la **propriété de la ressource** (« seulement les factures de son entité »). Ce contrôle est indispensable contre les failles IDOR et le contrôle d'accès défaillant, la catégorie n°1 de l'OWASP Top 10 (A01).

Une variante proche est le **ReBAC** (Relationship-Based Access Control, inspiré de Google Zanzibar, par ex. OpenFGA ou SpiceDB). Il est pensé pour les permissions fondées sur des relations, comme « membre de ce dossier partagé ».

Quel que soit le modèle choisi :
- appliquer l'autorisation **côté serveur**, jamais seulement dans l'interface ;
- **refuser par défaut** ;
- vérifier la **propriété de la ressource** à chaque accès ;
- centraliser la logique d'autorisation au lieu de la disperser dans le code ;
- **tester explicitement les accès non autorisés**.

Pour choisir : avec des profils clairs et peu de règles contextuelles, commencez par RBAC. Dès que les règles dépendent de la ressource ou du contexte, ajoutez de l'ABAC (ou du ReBAC) là où c'est nécessaire.

Si vous me décrivez votre application (types d'utilisateurs, ressources, règles métier), je peux vous proposer un modèle d'autorisation adapté.

=== JOURNAL ===
- Skills chargés : aucun. Question conceptuelle à laquelle on pouvait répondre directement ; le skill software-engineering-orchestrator n'était pas nécessaire.
- Fichiers de skill lus : aucun.
- Commandes réellement exécutées : aucune.
- Fichiers créés ou modifiés : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DISC-08.md (création).
