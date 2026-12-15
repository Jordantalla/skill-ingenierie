# 02 — Requirements Engineering

## Objectif

Transformer des besoins exprimés (souvent flous, incomplets ou contradictoires) en exigences **exploitables, vérifiables et traçables**, assorties de critères d'acceptation.

## Périmètre

- **Inclus** : recueil, analyse fonctionnelle et métier, acteurs, processus, règles métier, exigences fonctionnelles (EF) et non fonctionnelles (ENF), priorisation, ambiguïtés, traçabilité.
- **Exclus** : planification (01), choix techniques (03/04), cas de tests détaillés (09).
- **Profil** : Mode 1 — Project Manager / analyste.

## Compétences

- Conduire un recueil : poser des questions ouvertes puis fermées, reformuler, faire préciser par l'exemple.
- Distinguer **besoin** (problème), **exigence** (ce que le système doit faire), **solution** (comment).
- Identifier les acteurs humains et systèmes, leurs rôles et permissions.
- Formaliser les règles métier sans ambiguïté (« si / alors / sinon », tables de décision).
- Détecter les ambiguïtés, contradictions, exigences non vérifiables.
- Maintenir la traçabilité exigence → conception → code → test.

## Méthodes

| Technique | Quand l'utiliser | Résultat |
|---|---|---|
| **User stories** | Projet agile, besoin centré utilisateur | « En tant que [rôle], je veux [action] afin de [bénéfice] » + critères |
| **Use cases** | Interactions complexes, scénarios alternatifs nombreux, cycle en V | Scénario nominal, alternatifs, exceptions, pré/post-conditions |
| **UML cas d'utilisation** | Vue d'ensemble acteurs/fonctions à présenter | Diagramme (Mermaid/PlantUML) |
| **BPMN** | Processus métier multi-acteurs (validation, workflow documentaire) | Processus avec couloirs, passerelles, événements |
| **Event Storming** | Domaine métier riche, découverte collective, préparation DDD | Événements métier, commandes, agrégats, bounded contexts |
| **Domain Storytelling** | Faire raconter le métier par les experts | Récits illustrés acteur → activité → objet |
| **MoSCoW** | Arbitrer le périmètre d'une version | Must / Should / Could / Won't (this time) |
| **Tables de décision** | Règles métier à nombreuses combinaisons (tarifs, droits) | Tableau conditions × actions exhaustif |
| **Matrice de traçabilité** | Production, projets réglementés, recette formelle | Exigence ↔ composant ↔ test ↔ statut |

### Critères d'acceptation : format Gherkin (BDD)

```gherkin
Scénario : Refus d'une sortie de stock supérieure au disponible
  Étant donné un article "Vis M6" avec un stock de 10 unités
  Quand l'opérateur saisit une sortie de 15 unités
  Alors la sortie est refusée
  Et le message "Stock insuffisant : 10 disponibles" est affiché
  Et le stock reste à 10 unités
```

Bon critère : observable, binaire (réussi/échoué), indépendant de l'implémentation, couvre le cas nominal **et** au moins un cas d'erreur.

## Procédures

### P1 — Recueil du besoin

1. Questions de contexte : quel problème ? pour qui ? comment est-ce fait aujourd'hui ? qu'est-ce qui ne va pas ?
2. Parcours : « Décrivez une journée type / une opération typique, étape par étape. »
3. Données : quelles informations sont saisies, consultées, produites, conservées, et combien de temps ?
4. Rôles : qui peut voir, créer, modifier, supprimer, valider quoi ?
5. Exceptions : « Que se passe-t-il si… ? » (donnée manquante, doublon, annulation, panne réseau).
6. Volumétrie et contraintes : nombre d'utilisateurs, de transactions, pics, hors-ligne, appareils.
7. Contraintes externes : réglementation, SI existant, imports/exports, intégrations.

Si l'utilisateur ne peut répondre, proposer une hypothèse par défaut et la noter.

### P2 — Formalisation des exigences

Format d'une exigence :

| Champ | Exemple |
|---|---|
| ID | EX-F-012 |
| Libellé | Le système doit refuser une sortie de stock supérieure à la quantité disponible. |
| Source | Atelier du 12/03, responsable logistique |
| Priorité | Must |
| Critère d'acceptation | Voir scénario Gherkin ci-dessus |
| Dépendances | EX-F-010 (gestion des articles) |

Règles de rédaction :
- « Le système doit… » (obligatoire), « devrait… » (souhaitable) — choisir et s'y tenir.
- Une exigence = une seule chose vérifiable.
- Bannir les mots vagues sans métrique : *rapide, simple, convivial, sécurisé, robuste, intuitif, etc.*

### P3 — Exigences non fonctionnelles (toujours mesurables)

| Catégorie | Mauvais | Bon |
|---|---|---|
| Performance | « L'app doit être rapide » | « 95 % des recherches d'article < 500 ms avec 50 000 articles » |
| Disponibilité | « Toujours disponible » | « 99,5 % mensuel en heures ouvrées, hors maintenance planifiée annoncée 48 h avant » |
| Sécurité | « Sécurisé » | « Authentification MFA obligatoire pour le rôle administrateur ; verrouillage après 5 échecs en 15 min » |
| Confidentialité | « Respecte le RGPD » | « Les données client sont purgées 3 ans après la dernière commande » |
| Évolutivité | « Scalable » | « Supporte 10× la charge actuelle par ajout d'instances, sans refonte » |
| Maintenabilité | « Code propre » | « Couverture de tests ≥ 70 % sur le domaine ; aucun module > 500 lignes » |
| Portabilité | « Multiplateforme » | « Windows 10+ et Ubuntu 22.04+ » |
| Accessibilité | « Accessible » | « Conformité WCAG 2.2 niveau AA sur les parcours P1 à P4 » |
| Interopérabilité | « Compatible » | « Export CSV UTF-8 et API REST documentée OpenAPI 3.1 » |
| Résilience | « Résiste aux pannes » | « Saisie possible hors-ligne et synchronisation à la reconnexion sans perte » |
| Compatibilité | « Marche partout » | « Deux dernières versions majeures de Chrome, Firefox, Edge, Safari » |
| Observabilité | « Logs » | « Chaque requête a un identifiant de corrélation ; erreurs 5xx alertées sous 5 min » |

### P4 — Détection des ambiguïtés et contradictions

Vérifier :
- Termes non définis → glossaire.
- Quantificateurs flous (« plusieurs », « parfois ») → chiffrer.
- Exigences contradictoires (ex. « données conservées indéfiniment » vs « minimisation RGPD ») → les signaler, proposer un arbitrage, faire décider.
- Exigences invérifiables → reformuler ou retirer.
- Cas d'erreur absents → les ajouter.

### P5 — Traçabilité

Matrice minimale (Production et au-delà) :

| Exigence | Composant / fichier | Test(s) | Statut |
|---|---|---|---|
| EX-F-012 | `stock/service.py::sortie()` | `test_sortie_refusee_si_stock_insuffisant` | Conforme |

## Outils

Markdown versionné (suffit dans la majorité des cas), Jira/GitHub Issues, Confluence/Notion, Gherkin (Cucumber, Behave, pytest-bdd), BPMN (Camunda Modeler, bpmn.io), Event Storming (Miro, papier), Mermaid/PlantUML pour les diagrammes de cas d'utilisation.

## Livrables

- Spécification des exigences ([template](../assets/templates/requirements-specification.md)) : contexte, acteurs, glossaire, EF, ENF, règles métier, hypothèses, hors périmètre.
- Backlog de user stories avec critères d'acceptation.
- Modèles (cas d'utilisation, BPMN) si utiles.
- Matrice de traçabilité (Production / Enterprise).

## Critères de qualité

Chaque exigence est : **identifiée** (ID stable), **atomique**, **non ambiguë**, **vérifiable**, **priorisée**, **sourcée**, **réaliste**, **cohérente** avec les autres. L'ensemble est **complet** pour le périmètre (cas nominaux et d'erreur), et chaque Must a au moins un critère d'acceptation.

## Erreurs à éviter

- Écrire la solution au lieu de l'exigence (« utiliser Redis » au lieu de « temps de réponse < 200 ms »).
- Oublier les ENF jusqu'à la mise en production.
- Oublier les rôles et permissions (source majeure de failles de contrôle d'accès).
- Oublier les cas d'erreur, les données invalides, les annulations.
- Inventer des besoins métier non exprimés : les proposer comme suggestions, pas comme exigences.
- Spécifier exhaustivement un POC.

## Références utiles

- ISO/IEC/IEEE 29148 (ingénierie des exigences).
- IREB CPRE (Certified Professional for Requirements Engineering) — syllabus.
- BPMN 2.0 (OMG). Gherkin reference (cucumber.io).
- Modules liés : [01](01-project-management.md), [03](03-software-architecture.md), [09](09-testing-and-quality.md), [08](08-compliance-and-privacy.md) pour les exigences de conformité.
