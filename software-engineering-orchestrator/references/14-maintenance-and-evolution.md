# 14 — Software Maintenance & Evolution

## Objectif

Préparer et assurer la **pérennité** des solutions livrées : corriger, adapter, améliorer et prévenir, en maîtrisant la dette technique, les dépendances, les versions et la compatibilité, et en anticipant les effets de chaque évolution sur l'existant.

## Périmètre

- **Inclus** : maintenance corrective, adaptative, perfective, préventive ; refactoring ; dette technique ; versionnement sémantique ; montées de version ; gestion des dépendances ; compatibilité ascendante ; migrations ; dépréciation.
- **Exclus** : procédure détaillée de correction d'un bug ([workflows/bug-fixing.md](workflows/bug-fixing.md)) et de refactoring ([workflows/refactoring.md](workflows/refactoring.md)), qui appliquent ce module.
- **Profil** : Senior Developer + Architect.

## Compétences

- Analyser l'impact d'une modification (code appelant, données, API publiques, intégrations, documentation).
- Refactorer par petites étapes sûres sous couverture de tests.
- Identifier, qualifier et prioriser la dette technique.
- Planifier les montées de version (langage, framework, SGBD, OS) avant la fin de support.
- Faire évoluer une API ou un schéma sans casser les clients.

## Méthodes

### Types de maintenance

| Type | Déclencheur | Exemple |
|---|---|---|
| Corrective | Anomalie | Calcul de TVA erroné |
| Adaptative | Changement d'environnement | Nouvelle version d'OS, réglementation, API tierce modifiée |
| Perfective | Amélioration demandée | Nouvel export, meilleure performance |
| Préventive | Réduction de risque futur | Mise à jour de dépendances, refactoring d'un point chaud |

### Dette technique

Qualifier chaque élément : **description**, **localisation**, **impact** (ralentit le développement, risque de bug, risque de sécurité, performance), **intérêt** (coût récurrent), **coût de remboursement**, **priorité**. Registre tenu dans le backlog avec une étiquette dédiée. Allouer une part régulière de capacité (souvent 10 à 20 %) plutôt que des « grands nettoyages ». Prioriser les points chauds : fichiers à la fois complexes **et** fréquemment modifiés (`git log` + métriques de complexité).

### Versionnement sémantique (SemVer)

`MAJEUR.MINEUR.CORRECTIF` : MAJEUR = changement incompatible ; MINEUR = fonctionnalité compatible ; CORRECTIF = correction compatible. Pré-versions : `2.0.0-rc.1`. Définir ce qui constitue l'**API publique** (endpoints, format de fichiers, CLI, schéma d'export, bibliothèque).

### Compatibilité et dépréciation

1. Annoncer la dépréciation (CHANGELOG, documentation, en-tête `Deprecation`/`Sunset` pour les API HTTP, avertissement à l'exécution).
2. Fournir une alternative et un guide de migration.
3. Maintenir l'ancien comportement pendant une période définie (ex. une version majeure ou N mois).
4. Mesurer l'usage restant avant suppression.
5. Supprimer dans une version majeure.

### Gestion des dépendances

- Automatiser la détection (Dependabot, Renovate) ; regrouper les mises à jour mineures ; traiter les mises à jour de sécurité en priorité.
- Lire les notes de version et guides de migration avant une montée majeure.
- Suivre les dates de fin de support (endoflife.date, sites officiels) des langages, frameworks, SGBD et OS.
- Supprimer les dépendances inutilisées.

## Procédures

### P1 — Analyse d'impact avant évolution

1. Identifier les éléments modifiés (fonctions, tables, endpoints, fichiers de configuration).
2. Rechercher tous les usages (recherche textuelle, « find references », appels externes, rapports, scripts).
3. Identifier les consommateurs externes (clients API, intégrations, exports, utilisateurs).
4. Évaluer les données existantes (migration nécessaire ? valeurs invalides au regard d'une nouvelle contrainte ?).
5. Lister les tests à ajouter ou adapter.
6. Classer le changement (correctif / mineur / majeur) et prévoir la communication.

### P2 — Montée de version d'un framework ou d'un langage

1. Vérifier la version cible et sa période de support dans les sources officielles.
2. Lire le guide de migration et les changements incompatibles.
3. S'assurer d'une suite de tests passante **avant** la montée.
4. Monter par étapes (version par version majeure si recommandé), en commençant par les dépendances.
5. Corriger les avertissements de dépréciation de la version actuelle d'abord.
6. Exécuter tests, linters, build ; tests manuels des parcours critiques.
7. Déployer d'abord en test ; prévoir le retour arrière.

### P3 — Migration de données ou de système

Inventaire des données → règles de transformation → nettoyage → migration à blanc sur copie → contrôles de complétude et de cohérence (comptages, sommes de contrôle, échantillons) → plan de bascule et de retour arrière → migration → vérification → décommissionnement de l'ancien système après période d'observation. Migration destructive ou en production : validation humaine explicite.

### P4 — Plan de maintenance

Contenu : périmètre, types de maintenance couverts, processus de signalement et de tri des anomalies, niveaux de sévérité et délais de traitement cibles, calendrier des mises à jour (dépendances, OS), surveillance, sauvegardes, revue périodique de la dette, feuille de route des évolutions.

### P5 — Tri des anomalies en maintenance

| Sévérité | Critère | Délai de prise en charge indicatif |
|---|---|---|
| Bloquante | Service indisponible, perte ou fuite de données, faille exploitée | immédiat, correctif à chaud |
| Majeure | Fonction importante inutilisable sans contournement | prochaine version corrective |
| Mineure | Contournement possible | planifiée dans le backlog |
| Cosmétique | Aucun impact fonctionnel | au fil de l'eau |

Les délais réels relèvent de l'organisation ou du contrat de maintenance ; les définir explicitement plutôt que les supposer.

## Outils

Dependabot, Renovate, endoflife.date, outils de refactoring des IDE, analyse de complexité (SonarQube, radon, lizard), `git log`/`git blame`, outils de migration de schéma (voir [04](04-database-engineering.md)), OpenRewrite (Java), codemods (jscodeshift), pyupgrade, .NET Upgrade Assistant.

## Livrables

- Analyse d'impact (pour toute évolution significative).
- Registre de la dette technique.
- CHANGELOG et notes de version, guides de migration.
- Plan de maintenance et feuille de route.
- Plan de montée de version / de migration.

## Critères de qualité

- Chaque évolution significative est précédée d'une analyse d'impact.
- Aucun changement incompatible sans version majeure et communication.
- Dépendances et plateformes dans leur période de support, ou risque documenté.
- Dette technique visible, qualifiée et traitée régulièrement.
- Chaque correction s'accompagne d'un test de non-régression.

## Erreurs à éviter

- Réécriture complète « pour repartir propre » sans analyse coût/risque.
- Mélanger refactoring et changement fonctionnel.
- Laisser les dépendances dériver plusieurs versions majeures en arrière.
- Supprimer une fonctionnalité ou un champ d'API sans dépréciation.
- Mettre à jour en masse sans tests.
- Ignorer les données existantes lors de l'ajout d'une contrainte.

## Références utiles

- Semantic Versioning (semver.org) ; Keep a Changelog.
- ISO/IEC 14764 (maintenance logicielle).
- « Refactoring » (M. Fowler) ; « Working Effectively with Legacy Code » (M. Feathers).
- RFC 8594 (en-tête Sunset) et en-tête HTTP Deprecation (vérifier le statut de normalisation).
- Liés : [05](05-clean-code-and-development.md), [04](04-database-engineering.md), [13](13-technical-documentation.md), [15](15-technical-audit.md).
