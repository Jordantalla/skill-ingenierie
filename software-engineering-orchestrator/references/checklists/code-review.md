# Checklist — Revue de code

> Usage : sur chaque diff avant de le déclarer terminé ([05](../05-clean-code-and-development.md) P2). Priorité : correction et sécurité > régressions > conception > lisibilité > style. Classer chaque remarque : **Bloquant** / **Important** / **Suggestion**.

## Correction

| ID | Contrôle | Statut | Remarque |
|---|---|---|---|
| CR-01 | Le code fait ce que l'exigence demande (critères d'acceptation) | | |
| CR-02 | Cas limites traités : vide, null, zéro, négatif, très grand, unicode, doublon | | |
| CR-03 | Erreurs gérées au bon niveau ; aucune exception avalée | | |
| CR-04 | Concurrence : pas de « vérifier puis agir » non atomique sur données partagées | | |
| CR-05 | Ressources libérées (fichiers, connexions, verrous) | | |
| CR-06 | Calculs monétaires en décimal ; dates avec fuseau | | |

## Sécurité

| ID | Contrôle | Statut | Remarque |
|---|---|---|---|
| CR-10 | Entrées externes validées | | |
| CR-11 | Requêtes paramétrées ; pas de shell avec entrée ; chemins contrôlés | | |
| CR-12 | Autorisation vérifiée pour les nouvelles routes/opérations | | |
| CR-13 | Aucun secret ni donnée sensible dans le code ou les logs | | |
| CR-14 | Sorties encodées (XSS) | | |

## Régression et compatibilité

| ID | Contrôle | Statut | Remarque |
|---|---|---|---|
| CR-20 | Tests existants passants (exécutés) | | |
| CR-21 | Nouveau comportement testé, y compris un cas d'erreur | | |
| CR-22 | Contrats publics (API, formats, schéma) inchangés ou version adaptée | | |
| CR-23 | Migrations réversibles et compatibles N-1 | | |
| CR-24 | Appelants du code modifié vérifiés | | |

## Conception et lisibilité

| ID | Contrôle | Statut | Remarque |
|---|---|---|---|
| CR-30 | Conforme à l'architecture et aux conventions du projet | | |
| CR-31 | Responsabilités claires ; pas de duplication de règle métier | | |
| CR-32 | Noms explicites ; pas de nombres magiques | | |
| CR-33 | Pas d'abstraction ou de dépendance inutile | | |
| CR-34 | Pas de code mort, de debug ou de code commenté | | |
| CR-35 | Commentaires utiles (le pourquoi) ; API publiques documentées | | |

## Outillage et livraison

| ID | Contrôle | Statut | Remarque |
|---|---|---|---|
| CR-40 | Linter, formatter, type checker passants (exécutés) | | |
| CR-41 | Build réussi | | |
| CR-42 | Nouvelles dépendances évaluées (nécessité, licence, vulnérabilités) | | |
| CR-43 | Documentation / CHANGELOG mis à jour si comportement visible modifié | | |
| CR-44 | Diff focalisé sur l'objectif (pas de changements non liés) | | |
