# Workflow — Nouveau projet

> Applique le workflow universel (SKILL.md §5) à un projet sans code existant. Proportionner chaque étape au niveau de maturité.

## Déclencheurs

« Je veux créer… », « nouvelle application », « développe-moi un logiciel de… », « j'ai une idée de SaaS… ».

## Étape 0 — Initialisation (toujours)

1. Reformuler le besoin en une phrase.
2. Identifier : catégorie (desktop, web, mobile, SaaS, API, cloud, IA, SI, hybride), utilisateurs, maturité visée (POC / MVP / Production / Enterprise), contraintes connues, livrables attendus.
3. Poser **au plus 3 à 5 questions groupées** sur ce qui change l'architecture ou la sécurité. Questions types :
   - Combien d'utilisateurs, mono- ou multi-poste/organisation ?
   - Données personnelles ou sensibles ?
   - Hors-ligne nécessaire ? Plateformes cibles ?
   - Intégrations avec un SI existant ?
   - Contraintes de technologie, d'hébergement, de budget ?
4. Si l'utilisateur veut avancer sans répondre : hypothèses raisonnables, énoncées explicitement.

**Sortie** : fiche d'initialisation (quelques lignes pour un POC ; [project-charter](../../assets/templates/project-charter.md) pour MVP+).

## Étape 1 — Exigences

Module [02](../02-requirements-engineering.md). Lister acteurs, fonctionnalités Must/Should/Could, ENF chiffrées, règles métier, cas d'erreur, hors périmètre. Critères d'acceptation pour chaque Must.

**Sortie** : [requirements-specification](../../assets/templates/requirements-specification.md) (allégée pour MVP).

## Étape 2 — Faisabilité et risques

Modules [01](../01-project-management.md), [07](../07-cybersecurity-engineering.md), [08](../08-compliance-and-privacy.md). Points durs techniques (spike si incertitude), dépendances externes, contraintes réglementaires, 5 à 10 risques principaux.

**Sortie** : registre des risques ([template](../../assets/templates/risk-register.md)).

## Étape 3 — Architecture

Module [03](../03-software-architecture.md) (+ [04](../04-database-engineering.md)). Drivers, style (monolithe modulaire par défaut), C4 contexte/conteneurs, modèle de données, frontières de confiance, ADR des décisions structurantes. Modèle de menace proportionné (STRIDE léger pour MVP).

**Sortie** : [technical-specification](../../assets/templates/technical-specification.md), ADR, [threat model](../../assets/templates/threat-model-template.md).

## Étape 4 — Stack

Comparatif justifié (grille du module 03). Vérifier versions stables courantes et licences dans les sources officielles. ADR.

## Étape 5 — UX/UI (si interface)

Module [06](../06-ui-ux-engineering.md) : parcours, écrans clés, design tokens, états, accessibilité.

## Étape 6 — Socle technique [Claude Code]

Module [10](../10-devops-and-cloud.md) P1 : structure du projet, Git, dépendances avec lockfile, linter/formatter/typage, tests exécutables, configuration par variables d'environnement, `.env.example`, `.gitignore`, CI minimale, README. **Vérifier** que le squelette se lance et que la suite de tests (même vide) s'exécute.

## Étape 7 — Implémentation incrémentale

Module [05](../05-clean-code-and-development.md) P1. Ordre recommandé :
1. **Tranche verticale** du parcours le plus critique de bout en bout (UI → logique → données) — valide l'architecture tôt.
2. Authentification et autorisation (si applicables) avant les fonctionnalités qui en dépendent.
3. Fonctionnalités Must par ordre de valeur/risque.
4. Should/Could si le temps le permet.

Chaque incrément : objectif, fichiers, tests, exécution réelle, compte rendu.

## Étape 8 — Sécurité et conformité

[checklists/security-review.md](../checklists/security-review.md) ; mise à jour du modèle de menace ; analyse RGPD si données personnelles.

## Étape 9 — Qualité

[checklists/testing-review.md](../checklists/testing-review.md) : suite complète, couverture des parcours critiques, accessibilité, performance si ENF.

## Étape 10 — Déploiement

[workflows/production-readiness.md](production-readiness.md) si Production ; sinon instructions d'installation/lancement vérifiées. **Aucun déploiement en production sans validation explicite.**

## Étape 11 — Maintenance

Plan de maintenance minimal (dépendances, sauvegardes, signalement d'anomalies) — module [14](../14-maintenance-and-evolution.md).

## Proportionnalité

| Étape | POC | MVP | Production | Enterprise |
|---|---|---|---|---|
| 0-2 | 1 note commune | courts documents | complets | formels + validation |
| 3-4 | 1 paragraphe + 1 ADR | C4-1/2 + ADR clés | complet | complet + revue |
| 5 | minimal | écrans clés + tokens | complet | complet + tests utilisateurs |
| 6 | lancer + README | + CI + lint | + SAST/SCA + env séparés | + gates + SBOM |
| 8-9 | limites déclarées | checklists | checklists + tests auto | + revue indépendante |
| 10-11 | — | simple | plan + rollback | + PRA + SLO |

## Sortie finale

Rapport de livraison (SKILL.md §10), avec l'état réel et les limites. Un POC est présenté comme un POC.
