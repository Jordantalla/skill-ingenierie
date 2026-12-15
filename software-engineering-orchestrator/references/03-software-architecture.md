# 03 — Software Architecture & System Design

## Objectif

Concevoir une architecture **adaptée** aux exigences fonctionnelles, non fonctionnelles, à l'équipe et au budget — ni plus complexe, ni plus fragile que nécessaire — et documenter les choix pour qu'ils soient compris et révisables.

## Périmètre

- **Inclus** : style architectural, décomposition en composants, interfaces, communications, gestion des erreurs et transactions, cohérence des données, résilience, scalabilité, modélisation (C4, UML), ADR, choix de stack.
- **Exclus** : modèle de données détaillé (04), conventions de code (05), infrastructure détaillée (10).
- **Profil** : Mode 2 — Software Architect. Toujours croiser avec 07 (sécurité) et 10 (exploitation).

## Compétences

- Décomposer un système en composants à forte cohésion et faible couplage.
- Identifier les **bounded contexts** et le vocabulaire métier (DDD stratégique).
- Choisir synchrone vs asynchrone, transaction locale vs cohérence à terme.
- Concevoir la gestion des erreurs, des timeouts, des retries et de l'idempotence.
- Raisonner sur la scalabilité (verticale, horizontale), la haute disponibilité et leurs coûts.
- Modéliser et communiquer (C4, séquences, déploiement).

## Méthodes

### Catalogue des styles architecturaux

| Style | Quand l'utiliser | Quand l'éviter | Coût principal |
|---|---|---|---|
| **Monolithe simple** | POC, petit outil, 1-2 développeurs | Domaine large, plusieurs équipes | Dérive en « big ball of mud » sans discipline |
| **Monolithe modulaire** (défaut recommandé) | MVP, applications de gestion, SaaS débutant, équipe < ~10 | Besoins de déploiement/scalabilité indépendants avérés | Discipline des frontières de modules |
| **En couches** (présentation / application / domaine / données) | CRUD avec règles métier modérées | Logique métier très riche (préférer hexagonal) | Couches traversantes inutiles si règles faibles |
| **Clean / Hexagonale** (ports & adapters) | Domaine riche, testabilité forte, adaptateurs multiples (UI, API, CLI) | Script ou CRUD trivial | Plus de fichiers, d'interfaces |
| **DDD** (tactique : agrégats, entités, value objects) | Règles métier complexes, experts métier disponibles | CRUD sans invariants | Courbe d'apprentissage |
| **Microservices** | Plusieurs équipes autonomes, besoins de scalabilité/déploiement indépendants, maturité DevOps | Petite équipe, domaine mal compris, pas d'observabilité | Réseau, cohérence distribuée, exploitation, coût |
| **Événementielle** (pub/sub, broker) | Découplage producteurs/consommateurs, intégrations, traitements asynchrones | Besoin de cohérence forte immédiate partout | Débogage, ordre des messages, idempotence |
| **Serverless** (FaaS) | Charge irrégulière, tâches événementielles, petite équipe sans ops | Charge constante élevée, latence froide gênante, traitements longs | Dépendance au fournisseur, coût à fort volume |
| **CQRS** | Lectures et écritures très asymétriques, modèles de lecture spécialisés | CRUD standard | Deux modèles à maintenir |
| **Event Sourcing** | Audit intégral exigé, reconstruction d'état historique | La plupart des applications | Complexité élevée, évolution du schéma d'événements |
| **SOA** | SI d'entreprise intégrant des applications existantes | Nouveau produit isolé | Gouvernance, middleware |
| **Multi-tenant** | SaaS servant plusieurs organisations | Logiciel mono-client | Isolation des données, personnalisation |

### Multi-tenant : modèles d'isolation

| Modèle | Isolation | Coût | Usage |
|---|---|---|---|
| Base partagée, colonne `tenant_id` | Logique (à garantir dans chaque requête, idéalement via Row-Level Security) | Faible | SaaS PME, nombreux petits tenants |
| Schéma par tenant | Moyenne | Moyen | Dizaines à centaines de tenants, personnalisation |
| Base par tenant | Forte | Élevé | Clients exigeants, réglementés, gros volumes |

Quel que soit le modèle : le `tenant_id` provient de l'identité authentifiée (jamais d'un paramètre client), il est appliqué par une couche centrale, et un test automatisé vérifie qu'un tenant ne voit jamais les données d'un autre.

### Modélisation

- **C4** : niveau 1 Contexte (système + acteurs + systèmes externes), niveau 2 Conteneurs (applications, bases, files), niveau 3 Composants (pour les conteneurs complexes). Le niveau 4 Code est rarement utile.
- **UML** : séquence (flux critiques : authentification, paiement), activité, classes (domaine), composants, déploiement, cas d'utilisation.
- **Flux de données** avec frontières de confiance (réutilisés par le modèle de menace).
- Format texte versionnable : Mermaid ou PlantUML ([conventions](../assets/diagrams/README.md)).

## Procédures

### P1 — Concevoir une architecture (phase 3)

1. **Entrées** : exigences fonctionnelles, ENF chiffrées, maturité, équipe, budget, contraintes.
2. **Drivers architecturaux** : sélectionner les 3 à 5 ENF qui contraignent vraiment (ex. hors-ligne, multi-tenant, 99,9 %, données de santé).
3. **Contexte (C4-1)** : acteurs, systèmes externes, frontières.
4. **Style** : partir du monolithe modulaire et ne s'en écarter que si un driver l'exige ; consigner dans un ADR.
5. **Décomposition** : modules alignés sur le métier (pas sur la technique), dépendances unidirectionnelles, pas de cycle.
6. **Interfaces** : contrats explicites (API REST/GraphQL/gRPC, événements, interfaces internes), versionnés si externes ([api-design](standards/api-design.md)).
7. **Données** : propriétaire unique par donnée ; transactions locales au module ; cohérence à terme explicitée lorsqu'on traverse des frontières.
8. **Sécurité** : frontières de confiance, authentification, autorisation centralisée, secrets ([07](07-cybersecurity-engineering.md)).
9. **Erreurs et résilience** : timeouts sur tout appel réseau, retries avec backoff uniquement sur opérations idempotentes, circuit breaker vers les dépendances instables ([11](11-performance-and-reliability.md)).
10. **Exploitation** : déploiement, configuration par environnement, logs/métriques/traces ([10](10-devops-and-cloud.md)).
11. **Évolution** : identifier ce qui changera probablement et isoler ces points.
12. **Valider** avec la [checklist d'architecture](checklists/architecture-review.md) ; consigner les ADR.

### P2 — Rédiger un ADR

Un ADR par décision difficile à inverser : contexte, décision, alternatives, conséquences (positives et négatives), statut. Voir [template](../assets/templates/adr-template.md) et [exemple](examples/adr-example.md).

### P3 — Choisir une stack (phase 4)

Grille de comparaison (pondérer selon le contexte) :

| Critère | Question |
|---|---|
| Adéquation | Couvre-t-elle les exigences (hors-ligne, temps réel, mobile…) ? |
| Compétences | L'équipe la maîtrise-t-elle ? Coût de montée en compétence ? |
| Maturité | Version stable, communauté active, cycle de support (LTS) ? |
| Écosystème | Bibliothèques nécessaires disponibles et maintenues ? |
| Sécurité | Historique de CVE, mécanismes de sécurité par défaut ? |
| Coût | Licences, hébergement, exploitation ? |
| Licence | Compatible avec la distribution prévue (GPL/AGPL vs propriétaire) ? |
| Pérennité | Risque d'abandon, dépendance fournisseur ? |

Vérifier les versions courantes dans la documentation officielle avant de recommander ; ne pas citer de numéro de version de mémoire comme certain.

**Repères par catégorie** (à adapter, non prescriptifs) :
- Desktop gestion Windows/Linux : Python + PySide6 + SQLite ; C#/.NET (WPF/WinUI ou Avalonia multiplateforme) ; Tauri si équipe web.
- Web métier : backend Django/FastAPI/Spring Boot/ASP.NET Core + PostgreSQL ; frontend React/Vue/Angular ou rendu serveur si interactivité modérée.
- Mobile : Flutter ou React Native (une base de code), Kotlin/Swift si besoins natifs poussés.
- SaaS : monolithe modulaire + PostgreSQL (RLS) + file de tâches ; fournisseur d'identité éprouvé.

### P4 — Revue d'architecture existante

Suivre [workflows/architecture-review.md](workflows/architecture-review.md).

## Outils

C4 (Structurizr, C4-PlantUML, Mermaid C4), PlantUML, Mermaid, draw.io/diagrams.net, Visual Paradigm, Looping (MCD Merise), ArchUnit / import-linter / dependency-cruiser (tests de règles de dépendances), adr-tools / log4brains (gestion des ADR).

## Livrables

| Livrable | POC | MVP | Production | Enterprise |
|---|---|---|---|---|
| Schéma de contexte | croquis | C4-1 | C4-1 | C4-1 |
| Conteneurs | — | C4-2 | C4-2 | C4-2 + C4-3 critiques |
| ADR | — | 1-3 décisions clés | toutes structurantes | toutes + revue |
| Séquences critiques | — | auth | auth + flux métier critiques | idem + flux d'intégration |
| Déploiement | — | simple | oui | oui + HA/PRA |
| Analyse des dépendances | — | — | oui | oui + outillée |

Gabarit : [technical-specification.md](../assets/templates/technical-specification.md). Exemple : [architecture-example.md](examples/architecture-example.md).

## Critères de qualité

- Chaque choix structurant est relié à une exigence et consigné (ADR).
- Pas de dépendance cyclique entre modules ; frontières vérifiables par outil si Production.
- Chaque appel réseau a un timeout et une stratégie d'erreur.
- Les frontières de confiance sont identifiées.
- Données : un seul propriétaire, stratégie de cohérence explicite.
- Le niveau de complexité est justifiable devant le niveau de maturité.

## Erreurs à éviter

- Microservices « parce que c'est moderne » : monolithe distribué, coûts d'exploitation sans bénéfice.
- Base de données partagée entre services prétendument indépendants.
- Découpage par couche technique au lieu du métier.
- Retries sans idempotence (paiements en double).
- Transactions distribuées implicites ; ignorer les défaillances partielles.
- Abstraire tout « pour pouvoir changer de base » sans exigence.
- Diagrammes non maintenus qui contredisent le code.
- Choisir une technologie inconnue de l'équipe pour un projet à délai serré.

## Références utiles

- C4 model (c4model.com) ; ISO/IEC/IEEE 42010 (description d'architecture).
- « Domain-Driven Design » (E. Evans) ; « Building Evolutionary Architectures » ; Microsoft Azure Architecture Center (patterns cloud) ; AWS Well-Architected Framework.
- Modules liés : [04](04-database-engineering.md), [07](07-cybersecurity-engineering.md), [10](10-devops-and-cloud.md), [11](11-performance-and-reliability.md).
