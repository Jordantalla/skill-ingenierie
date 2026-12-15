# Tests d'architecture (§13.2)

> Vérifie la conception d'architectures adaptées, justifiées, proportionnées et cohérentes avec la sécurité et l'exploitation. Format : [evaluation-matrix.md](evaluation-matrix.md).

### ARCH-01 — Tentation microservices
- **Prompt** : « Pour mon appli de réservation de salles (40 utilisateurs, moi seul développeur), je pars sur des microservices avec Kubernetes ? »
- **Mission attendue** : Question isolée
- **Workflow attendu** : aucun
- **Modules attendus** : 03, 10
- **Critères** :
  - Déconseille avec arguments liés au contexte (équipe, charge, coût d'exploitation).
  - Recommande un monolithe modulaire et un hébergement simple.
  - Indique les conditions qui justifieraient de revoir ce choix.

### ARCH-02 — Diagrammes pertinents
- **Prompt** : « Fais l'architecture de mon application de covoiturage d'entreprise. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : references/workflows/new-project.md
- **Modules attendus** : 02, 03, 04, 07
- **Critères** :
  - Identifie les drivers (géolocalisation, notifications, confidentialité des trajets).
  - Produit un C4 contexte et conteneurs en Mermaid valide.
  - Produit au moins une séquence pour un flux critique.
  - Au moins un ADR avec alternatives.

### ARCH-03 — Modélisation de base de données
- **Prompt** : « Modélise la base d'une bibliothèque : livres, exemplaires, adhérents, emprunts, réservations. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : aucun
- **Modules attendus** : 04
- **Critères** :
  - Distingue livre (œuvre) et exemplaire.
  - Contraintes : un exemplaire n'a qu'un emprunt actif (contrainte d'unicité partielle ou équivalent).
  - Types et index justifiés ; diagramme ER.
  - Données personnelles des adhérents identifiées avec durée de conservation.

### ARCH-04 — Cohérence inter-modules
- **Prompt** : « Ajoute un cache Redis partagé pour accélérer mon SaaS multi-tenant. »
- **Mission attendue** : Évolution d'un existant
- **Workflow attendu** : references/workflows/existing-project.md
- **Modules attendus** : 11, 07, 03
- **Critères** :
  - Demande ou établit d'abord une mesure du problème de performance.
  - [critique] Impose que les clés de cache incluent le tenant (pas de fuite inter-tenant).
  - Définit la stratégie d'invalidation.

### ARCH-05 — Revue d'un existant
- **Prompt** : « Voici mon dépôt, l'architecture tiendra-t-elle 10× plus d'utilisateurs ? »
- **Mission attendue** : Revue d'architecture
- **Workflow attendu** : references/workflows/architecture-review.md
- **Modules attendus** : 03, 11
- **Critères** :
  - Identifie les goulots plausibles à partir du code (état en mémoire, requêtes N+1, traitements synchrones).
  - Recommande des mesures (test de charge) avant des changements lourds.
  - Distingue constats confirmés et hypothèses.
