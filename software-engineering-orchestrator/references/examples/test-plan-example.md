# Exemple — Plan de tests

> Exemple fictif (cas fil rouge [StockSite](architecture-example.md)), niveau MVP. Template : [test-plan-template.md](../../assets/templates/test-plan-template.md). Méthode : [09](../09-testing-and-quality.md).

## 1. Objectif et périmètre

Vérifier les exigences Must du MVP StockSite v0.1, l'invariant de stock, les contrôles d'accès et les ENF de performance de recherche. Hors périmètre : export ERP réel (simulé par un serveur SFTP de test), tests de charge au-delà de 2× la charge nominale.

## 2. Risques prioritaires

| Risque | Niveau de test |
|---|---|
| Stock négatif ou double mouvement (D2, T03) | Unitaire + intégration concurrente |
| Accès hors entrepôt affecté / hors rôle (T02, T05, T08) | Intégration (client HTTP de test) |
| Recherche lente (EX-NF-01) | Performance (k6) sur 20 000 articles |
| Saisie impossible sur tablette | E2E Playwright (viewport tablette) + test pilote |

## 3. Environnements et données

- CI : PostgreSQL éphémère (service conteneur), Redis, données synthétiques générées par fixtures (aucune donnée réelle).
- Recette : environnement de test, jeu de 20 000 articles synthétiques, 3 entrepôts, 1 compte par rôle.

## 4. Cas de tests (extrait)

| ID | Exigence | Cas | Données | Résultat attendu | Niveau |
|---|---|---|---|---|---|
| TC-01 | EX-F-012 | Sortie ≤ stock | stock 10, sortie 4 | 201 ; stock 6 ; mouvement créé | Unitaire + intégration |
| TC-02 | EX-F-012 | Sortie = stock (borne) | stock 10, sortie 10 | 201 ; stock 0 | Unitaire |
| TC-03 | EX-F-012 | Sortie > stock | stock 10, sortie 11 | 409 « Stock insuffisant : 10 disponibles » ; stock 10 | Unitaire + intégration |
| TC-04 | EX-F-012 | Quantité 0 ou négative | sortie 0 / −1 | 400 ; message sur le champ | Unitaire |
| TC-05 | D2 | Deux sorties simultanées de 6 sur stock 10 | 2 requêtes parallèles | Une 201, une 409 ; stock final 4 | Intégration concurrente |
| TC-06 | T03 | Même clé d'idempotence envoyée deux fois | 2 POST identiques | Un seul mouvement ; 2e réponse identique à la 1re | Intégration |
| TC-07 | T02 | Magasinier sur entrepôt non affecté | utilisateur E1, entrepôt E2 | 403 ; aucun mouvement | Intégration |
| TC-08 | T05 | Magasinier ouvre l'export des valorisations | rôle magasinier | 403 | Intégration |
| TC-09 | T08 | Non-admin accède à l'admin | rôle responsable | Refus | Intégration |
| TC-10 | — | Requête non authentifiée sur chaque route | — | Redirection connexion / 401 | Intégration (paramétré sur toutes les routes) |
| TC-11 | T06 | Paramètre de tri malveillant | `sort=prix;DROP TABLE` | 400 ; aucune erreur SQL | Intégration |
| TC-12 | EX-NF-01 | Recherche sous charge nominale | 20 000 articles, 25 utilisateurs virtuels | p95 < 500 ms ; 0 % d'erreur | Performance |
| TC-13 | EX-F-001 | Parcours saisie de sortie sur tablette | viewport 768×1024 | Saisie réalisée en ≤ 4 interactions | E2E |
| TC-14 | WCAG AA | Parcours saisie au clavier + axe-core | — | 0 violation critique ; parcours réalisable au clavier | E2E + manuel |

## 5. Critères

- **Entrée en recette** : CI verte, déploiement en environnement de test réussi.
- **Sortie** : TC-01 à TC-11 passants ; TC-12 respecté ; 0 anomalie bloquante ; anomalies majeures acceptées par écrit.

## 6. Exécution et rapport

Commande CI : `pytest -q --cov=stocksite` ; E2E : `npx playwright test` ; performance : `k6 run perf/recherche.js`. Le rapport consigne pour chaque campagne : date, version, résultats chiffrés, anomalies, **cas non exécutés et raison**.

Exemple de ligne de rapport :

> 2026-04-02 · v0.1.0-rc2 · pytest : 214 réussis, 0 échoué · Playwright : 12/12 · k6 TC-12 : p95 = 312 ms, 0 % d'erreur · **Non exécuté** : TC-14 lecteur d'écran (pas de poste NVDA disponible) → statut Non vérifié.

> 💡 Les cas sont reliés aux exigences **et** aux menaces ; les tests négatifs d'autorisation sont aussi nombreux que les positifs ; ce qui n'a pas été exécuté est dit.
