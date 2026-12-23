# 11 — Performance et fiabilité

## Objectif

Des objectifs chiffrés, mesurés, et une reprise testée. Capacité, cache, réplication, files : [system-design](standards/system-design.md).

## Règles

- **Mesurer avant d'optimiser** : symptôme précis (endpoint, percentile, charge), volume réaliste, profil ou trace, une correction à la fois, même mesure après. Consigner avant et après. Percentiles, pas moyennes.
- **Suspects habituels** : N+1, index manquant, absence de pagination, appels en série, traitement long dans la requête ou le thread d'interface.
- **SLO** fixés avec le métier, plus stricts que le SLA. Indisponibilité sur 30 jours : 99 % ≈ 7 h 12 ; 99,5 % ≈ 3 h 36 ; 99,9 % ≈ 43 min ; 99,99 % ≈ 4 min. Chaque « 9 » doit répondre à un besoin payé.
- **Appels externes** : timeout inférieur à celui de l'appelant ; retry borné, idempotent, avec gigue, à **une seule** couche ; circuit breaker et réponse dégradée si la dépendance est instable.
- **Paiement, commande, virement** : clé d'idempotence côté serveur, piste d'audit.
- **Cache** : seulement sur du mesuré ; invalidation définie avant ; clé incluant tenant et utilisateur.
- **Budgets indicatifs** : API interactive p95 < 300-500 ms ; web LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 ; desktop < 100 ms, indicateur au-delà de 1 s.

## Test de charge

Mix de requêtes réaliste ; charge nominale, pic (×2-3), rupture, endurance ; critères tirés des SLO. **Jamais en production sans accord explicite.** L'injection de pannes suit la même règle.

## Reprise

RTO et RPO par système, avec le métier → mécanisme cohérent (sauvegarde, PITR, réplication, multi-zone) → runbook → **restauration testée**, durée comparée au RTO. Enterprise : PRA et exercices (perte de zone, corruption, rançongiciel). La réplication n'est pas une sauvegarde.

## Livrables

ENF chiffrées ; mesures avant/après ou rapport de charge ; SLO, RTO, RPO et restauration testée (Production) ; PRA testé (Enterprise). Liés : [04](04-database-engineering.md), [10](10-devops-and-cloud.md).
