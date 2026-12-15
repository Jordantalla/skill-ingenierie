# Workflow — Revue d'architecture

> Évaluer si l'architecture (documentée ou réelle) répond aux exigences actuelles et prévisibles, identifier les risques structurels et proposer des évolutions proportionnées.

## Déclencheurs

« Audite l'architecture », « est-ce que ça va tenir ? », « faut-il passer aux microservices ? », avant une phase de croissance, avant un investissement important.

## Étape 1 — Cadrer

- Objectif de la revue (validation d'une conception, préparation à la montée en charge, réduction de la dette, reprise d'un projet).
- Exigences et drivers : ENF chiffrées, évolutions prévues à 6-18 mois, contraintes (équipe, budget, conformité).
- Si les ENF ne sont pas connues : les faire préciser ou poser des hypothèses explicites.

## Étape 2 — Reconstituer l'architecture réelle [Claude Code]

- Lire la documentation existante (puis vérifier qu'elle correspond au code).
- Cartographier : conteneurs (applications, bases, files, services externes), modules internes et leurs dépendances (imports), flux principaux, déploiement.
- Produire des diagrammes C4 niveau 1-2 (Mermaid) de l'**existant réel**.
- Outils possibles : analyse des imports (pydeps, import-linter, dependency-cruiser, jdeps, NDepend), `git log` pour les points chauds.

## Étape 3 — Évaluer

Utiliser la [checklist d'architecture](../checklists/architecture-review.md). Axes :

| Axe | Questions |
|---|---|
| Adéquation | Les drivers sont-ils satisfaits ? Quelles exigences sont mal servies ? |
| Modularité | Frontières claires ? Cycles ? Modules « dieu » ? Logique métier dispersée ? |
| Données | Propriétaire unique ? Cohérence ? Base partagée entre composants « indépendants » ? |
| Sécurité | Frontières de confiance, autorisation centralisée, secrets, surface d'attaque |
| Résilience | Timeouts, retries, points uniques de défaillance, comportement en panne partielle |
| Scalabilité | Goulots (état en mémoire, base unique, traitements synchrones longs) |
| Exploitabilité | Déploiement, configuration, observabilité, sauvegardes |
| Évolutivité | Coût des changements prévus |
| Proportionnalité | Sur- ou sous-ingénierie par rapport au contexte ? |
| Cohérence | Conformité aux ADR existants ; écarts doc/code |

Méthode formelle possible pour les systèmes critiques : ATAM (scénarios de qualité, compromis, points de sensibilité).

## Étape 4 — Recommander

Pour chaque problème : constat (preuve), impact, options (au moins deux, dont « ne rien changer » si pertinent), recommandation, coût/risque, ordre de mise en œuvre. Les évolutions importantes donnent lieu à des ADR proposés.

Repères :
- « Passer aux microservices » n'est recommandé que si des besoins de déploiement/scalabilité indépendants et une organisation adaptée existent ; sinon, renforcer le monolithe modulaire.
- Préférer l'évolution progressive (extraction d'un module, étranglement) à la réécriture.

## Étape 5 — Restituer

Rapport ([audit-report-template](../../assets/templates/audit-report-template.md)) : synthèse, diagrammes de l'existant, constats, recommandations priorisées, ADR proposés, limites de la revue.
