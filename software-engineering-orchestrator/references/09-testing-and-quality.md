# 09 — Software Testing & Quality Assurance

## Objectif

Garantir, **preuves à l'appui**, que chaque fonctionnalité répond à ses exigences et que les évolutions ne dégradent pas l'existant ; identifier ce qui n'est pas vérifié.

## Périmètre

- **Inclus** : stratégie et plan de tests, tests automatisés à tous les niveaux, tests non fonctionnels (performance, sécurité, accessibilité), recette, rapports, couverture, gestion des anomalies.
- **Exclus** : tests de charge d'infrastructure détaillés (11), audit de sécurité approfondi (07/15).
- **Profil** : Mode 8 — QA Engineer.

## Compétences

- Dériver des cas de test des exigences (et non de l'implémentation).
- Choisir le bon niveau de test pour chaque risque.
- Concevoir des cas limites : partitions d'équivalence, valeurs aux bornes, tables de décision, transitions d'état.
- Écrire des tests déterministes, isolés, rapides et lisibles.
- Interpréter couverture et résultats sans les surestimer.

## Méthodes

### Pyramide des tests (répartition indicative)

| Niveau | Part | Vérifie | Vitesse |
|---|---|---|---|
| Unitaires | majorité | logique métier isolée | ms |
| Intégration | moyenne | composants + BD, file, API réelle ou conteneur | s |
| API / contrat | ciblée | contrats entre services/clients | s |
| End-to-end | quelques parcours critiques | parcours utilisateur complet via l'UI | s à min |
| Exploratoire / manuel | ponctuel | ce qui est difficile à automatiser, UX | — |

Le « trophée » (plus d'intégration) convient aux applications web fortement liées à la BD ; l'important est de couvrir les **risques**, pas de respecter une forme.

### Types de tests

| Type | Quand | Outil indicatif |
|---|---|---|
| Unitaire | toujours (logique métier) | pytest, JUnit 5, Jest, Vitest, xUnit/NUnit, go test |
| Intégration | accès BD, files, services externes | Testcontainers, base de test dédiée |
| Fonctionnel / système | vérifier les exigences de bout en bout | pytest + client HTTP, REST Assured |
| End-to-end | parcours critiques UI | Playwright, Cypress, Selenium |
| Régression | à chaque modification, en CI | toute la suite automatisée |
| Acceptation | validation métier, recette | Gherkin (Cucumber, Behave, pytest-bdd), scénarios manuels |
| Performance / charge / stress | ENF de performance, avant mise en prod | k6, JMeter, Locust, Gatling |
| Sécurité | authN/authZ, injections, configuration | tests unitaires d'accès, OWASP ZAP (DAST), Semgrep (SAST) |
| Accessibilité | toute UI | axe-core, Lighthouse, Pa11y + vérification manuelle clavier/lecteur d'écran |
| Compatibilité | navigateurs, OS, appareils | Playwright multi-navigateurs, matrices CI |
| Fiabilité / résilience | dépendances instables, PRA | injection de pannes, tests de restauration |
| Contrat | API consommées par d'autres équipes | Pact, Schemathesis (OpenAPI) |
| Mutation | évaluer la qualité réelle des tests | mutmut, Stryker, PIT |

### Approches

- **TDD** : utile pour la logique métier et les corrections de bugs (test qui échoue → correction → test qui passe).
- **BDD** : quand le métier valide les scénarios ; critères Gherkin = tests d'acceptation.
- **Risk-Based Testing** : intensifier les tests là où impact × probabilité est élevé (paiement, droits, suppression, calculs réglementaires).
- **Exploratoire** : sessions limitées dans le temps avec une charte (« explorer l'import CSV avec des fichiers malformés »).

### Techniques de conception de cas

- **Partitions d'équivalence** : un représentant par classe (valide, invalide, vide).
- **Valeurs aux bornes** : min-1, min, max, max+1 (ex. quantité 0, 1, stock, stock+1).
- **Tables de décision** pour les règles combinatoires.
- **Transitions d'état** : chaque transition permise et au moins une interdite.
- **Cas d'erreur** : null, chaîne vide, unicode, très long, type incorrect, doublon, concurrence, réseau coupé, timeout.
- **Sécurité** : utilisateur non authentifié, autre utilisateur, autre tenant, rôle insuffisant.

## Procédures

### P1 — Définir une stratégie de tests

1. Lister les risques principaux du produit (fonctionnels, sécurité, données, performance).
2. Pour chaque risque : niveau de test, outil, environnement, critère de réussite.
3. Définir les **critères d'entrée/sortie** de recette (ex. 0 anomalie bloquante, 0 majeure non acceptée, parcours P1-P5 passants).
4. Définir l'environnement et les **données de test** (synthétiques ou anonymisées ; jamais de données personnelles réelles sans base légale).
5. Intégrer en CI : unitaires + intégration à chaque push ; E2E au moins avant fusion/livraison.
6. Documenter ([template](../assets/templates/test-plan-template.md), [exemple](examples/test-plan-example.md)).

### P2 — Écrire un bon test

- Structure **Arrange / Act / Assert**, un comportement par test.
- Nom décrivant le comportement : `test_sortie_refusee_si_stock_insuffisant`.
- Déterministe : pas de dépendance à l'heure (injecter une horloge), à l'aléatoire (graine), à l'ordre des tests, au réseau externe.
- Isolé : chaque test prépare ses données et nettoie (transaction annulée, base éphémère).
- Assertions précises (valeur, message, état persistant), pas seulement « ne lève pas d'exception ».
- Mocks uniquement aux frontières (services externes) ; ne pas mocker ce que l'on teste.

### P3 — Exécution et rapport [Claude Code]

1. Exécuter réellement la suite (`pytest -q`, `npm test`, `mvn test`, `dotnet test`, `go test ./...`).
2. Rapporter : commande, nombre réussis/échoués/ignorés, échecs avec cause.
3. En cas d'échec : analyser la cause ; ne jamais affaiblir ou supprimer un test pour obtenir du vert.
4. Si l'exécution est impossible (dépendance absente, pas d'environnement) : statut **Non vérifié**, avec la raison et la commande à lancer.

### P4 — Couverture

- Mesurer (coverage.py, Istanbul/c8, JaCoCo, coverlet). Objectif indicatif : ≥ 80 % sur le domaine métier critique ; le chiffre global importe moins que la couverture des risques.
- Une couverture élevée ne prouve pas la qualité des assertions (→ tests de mutation sur le cœur métier si Enterprise).

### P5 — Gestion des anomalies

Fiche : titre, étapes de reproduction, résultat attendu, résultat obtenu, environnement/version, sévérité (Bloquante / Majeure / Mineure / Cosmétique), priorité, preuve (log, capture). Toute correction s'accompagne d'un test de non-régression.

### P6 — Recette

Exécuter les scénarios d'acceptation, consigner résultat par exigence, lister les réserves, obtenir la décision (acceptée / acceptée avec réserves / refusée) → procès-verbal de recette.

## Outils

Pytest, JUnit, Jest, Vitest, xUnit, Playwright, Cypress, Selenium, Postman/Newman, REST Assured, Testcontainers, k6, JMeter, Locust, OWASP ZAP, axe-core, Lighthouse, Pact, Schemathesis, mutmut, Stryker, PIT. Vérifier les versions et la compatibilité avant intégration.

## Livrables

| Livrable | POC | MVP | Production | Enterprise |
|---|---|---|---|---|
| Stratégie de tests | phrase | courte | oui | oui + risques |
| Plan / cas de tests | — | parcours critiques | oui | oui + traçabilité |
| Tests automatisés | logique clé | parcours critiques + authZ | CI complète | + mutation, contrat, perf |
| Rapports d'exécution | — | sortie CI | oui | archivés |
| Couverture | — | — | oui | oui + seuils en CI |
| Non-conformités / PV de recette | — | — | oui | formel |

## Critères de qualité

- Chaque exigence Must a au moins un test ; chaque bug corrigé a un test de non-régression.
- Les tests d'autorisation négatifs existent (accès refusé).
- La suite est déterministe (pas de tests instables tolérés).
- Les résultats rapportés proviennent d'une exécution réelle.
- Les parties non testées sont listées explicitement.

## Erreurs à éviter

- Tests qui reproduisent l'implémentation (mêmes calculs dans le test et le code).
- Ne tester que le cas nominal.
- Mocker la base de données pour tester des requêtes.
- Tests E2E pour tout : lents et fragiles.
- Déclarer « testé » après une simple compilation ou un lancement manuel non documenté.
- Commenter ou marquer `skip` un test en échec sans ticket ni justification.
- Utiliser des données de production réelles en test.

## Références utiles

- ISTQB Foundation Level Syllabus ; ISO/IEC/IEEE 29119 (tests logiciels).
- Documentation officielle de pytest, Playwright, k6.
- OWASP Web Security Testing Guide (WSTG) ; W3C WCAG 2.2 et ARIA Authoring Practices.
- Checklist : [testing-review.md](checklists/testing-review.md). Liés : [02](02-requirements-engineering.md), [07](07-cybersecurity-engineering.md), [11](11-performance-and-reliability.md).
