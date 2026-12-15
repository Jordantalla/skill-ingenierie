# Checklist — Revue des tests et de la qualité

> Usage : phase 9, avant livraison. Statuts : C · NC · PC · NV · NA. Un statut C exige une exécution réelle (commande + résultat).

## Couverture des exigences

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| TR-01 | Chaque exigence Must a au moins un test | | |
| TR-02 | Les critères d'acceptation ont été vérifiés | | |
| TR-03 | Les cas d'erreur et limites sont testés | | |
| TR-04 | Chaque anomalie corrigée a un test de non-régression | | |

## Niveaux de tests

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| TR-10 | Tests unitaires de la logique métier | | |
| TR-11 | Tests d'intégration (BD, services) sur dépendances réelles ou conteneurisées | | |
| TR-12 | Tests E2E des parcours critiques | | |
| TR-13 | Tests d'autorisation négatifs (non authentifié, autre utilisateur/tenant, rôle insuffisant) | | |
| TR-14 | Tests de performance si ENF de performance | | |
| TR-15 | Tests d'accessibilité (automatiques + clavier) si UI | | |
| TR-16 | Tests de compatibilité (navigateurs/OS cibles) | | |
| TR-17 | Tests de restauration de sauvegarde (Production+) | | |

## Qualité de la suite

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| TR-20 | Suite exécutée ; résultats rapportés (réussis/échoués/ignorés) | | |
| TR-21 | Aucun test instable toléré | | |
| TR-22 | Aucun test désactivé sans ticket ni justification | | |
| TR-23 | Tests exécutés en CI à chaque modification | | |
| TR-24 | Couverture mesurée ; zones critiques couvertes | | |
| TR-25 | Données de test sans données personnelles réelles | | |

## Recette et décision

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| TR-30 | Anomalies ouvertes classées par sévérité | | |
| TR-31 | Aucune anomalie bloquante ouverte | | |
| TR-32 | Anomalies majeures ouvertes acceptées explicitement | | |
| TR-33 | Liste explicite de ce qui n'a pas été testé | | |
| TR-34 | Décision de recette consignée (acceptée / réserves / refusée) | | |
