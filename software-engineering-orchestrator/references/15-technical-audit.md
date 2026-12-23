# 15 — Audit technique

## Objectif

Évaluer un existant par des constats prouvés, priorisés et actionnables.

## Règles

- **Chaque constat** : ID, domaine, sévérité, **confiance**, localisation (fichier:ligne), preuve, impact, recommandation, effort.
- **Sévérité** : Critique (exploitation ou panne probable, impact majeur) · Haute · Moyenne · Basse · Info.
- **Confiance** : Confirmé (reproduit ou démontré) · Probable (lu, non exécuté) · Possible (indice).
- **Regrouper par cause commune** (ex. pas de couche d'autorisation centrale → six constats). Dix risques classés valent mieux que deux cents remarques.
- Distinguer défaut et préférence de style ; juger selon la maturité visée ; signaler aussi ce qui est bien fait.
- Ne pas recommander une réécriture sans analyse coût/risque, ni conclure « aucune vulnérabilité » d'un outil.
- Sans accord : ni test actif, ni accès production, ni installation d'outil, ni envoi de code à un tiers. Lire un script du dépôt avant de l'exécuter.

## Procédure

1. **Cadrer** : décision à éclairer, domaines, profondeur, accès.
2. **Collecter** [Claude Code] : manifestes, docs, CI, `git log`, tests exécutés, outils déjà présents.
3. **Analyser** avec les checklists utiles : [architecture](checklists/architecture-review.md), [code](checklists/code-review.md), [sécurité](checklists/security-review.md), [données](checklists/database-review.md), [tests](checklists/testing-review.md), [déploiement](checklists/deployment-review.md). Ajouter UX, accessibilité, conformité et documentation selon le périmètre.
4. **Prioriser** : sévérité × effort ; Critique et Haute peu coûteuses d'abord ; plan court, moyen, long terme.

**Audit flash** : structure, trois parcours critiques lus de bout en bout, secrets et dépendances, tests exécutés, CI. Résultat : les dix premiers risques avec leur confiance.

## Livrables

[Rapport](../assets/templates/audit-report-template.md) : synthèse d'une page pour les décideurs, constats, plan de remédiation, **limites** (non exécuté, non accessible).
