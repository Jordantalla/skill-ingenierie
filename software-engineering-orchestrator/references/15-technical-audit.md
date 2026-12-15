# 15 — Technical Audit & Engineering Review

## Objectif

Évaluer la qualité globale d'un projet existant de manière **factuelle, priorisée et actionnable** : chaque constat est appuyé par une preuve technique et un niveau de confiance explicite.

## Périmètre

- **Domaines** : architecture, code source, sécurité, performance, bases de données, UX/UI, accessibilité, tests, infrastructure, dépendances, documentation, conformité, maintenabilité.
- **Types d'audit** : flash (quelques heures, vue d'ensemble), ciblé (un domaine), complet (tous domaines).
- **Profil** : Mode 10 — Technical Auditor, combiné aux profils spécialisés selon le domaine.
- **Hors périmètre sans autorisation explicite** : tests d'intrusion actifs, accès à la production, exécution de code non maîtrisé.

## Compétences

- Lire rapidement un code inconnu et en reconstruire l'architecture réelle.
- Distinguer symptôme, cause et risque.
- Classer et prioriser les constats selon l'impact et l'effort.
- Exprimer le niveau de confiance d'un constat.
- Rédiger pour deux publics : décideurs (synthèse) et développeurs (détails).

## Méthodes

### Échelle de sévérité

| Sévérité | Définition | Exemple |
|---|---|---|
| **Critique** | Exploitation ou panne probable avec impact majeur (fuite de données, perte de données, arrêt) | Injection SQL sur un endpoint public ; aucune sauvegarde |
| **Haute** | Impact important ou probabilité élevée | Absence d'autorisation sur des routes internes ; dépendance avec CVE exploitable |
| **Moyenne** | Impact modéré ou conditions d'exploitation restrictives | Absence de rate limiting ; couverture de tests faible sur le domaine |
| **Basse** | Impact faible, amélioration de qualité | Nommage incohérent ; documentation incomplète |
| **Info** | Observation sans risque direct | Bonne pratique déjà en place |

### Niveau de confiance

| Niveau | Signification |
|---|---|
| **Confirmé** | Reproduit, exécuté ou démontré (test, commande, preuve de concept autorisée) |
| **Probable** | Constaté dans le code ou la configuration, non exécuté |
| **Possible** | Indice indirect ; nécessite une vérification complémentaire |

### Priorisation

Matrice **sévérité × effort** : traiter d'abord Critique/Haute à effort faible (gains rapides), planifier Critique/Haute à effort élevé, regrouper Moyenne/Basse dans la dette technique.

### Indicateurs utiles (à mesurer, pas à supposer)

Nombre de dépendances obsolètes/vulnérables, couverture de tests, complexité cyclomatique des points chauds, taille des fichiers, duplication, fréquence de changement par fichier (`git log`), temps de build, nombre d'avertissements du linter.

## Procédures

### P1 — Conduire un audit

1. **Cadrer** : objectifs (décision d'investissement, reprise, préparation prod, sécurité), périmètre, domaines, profondeur, accès disponibles, contraintes. Confirmer avec l'utilisateur.
2. **Collecter** [Claude Code] :
   - structure, langages, frameworks et versions (manifestes, lockfiles) ;
   - README, docs, ADR, CLAUDE.md ;
   - `git log` (activité, contributeurs, fichiers les plus modifiés) ;
   - configuration (CI, Docker, IaC, environnements) ;
   - tests existants et leur exécution si possible ;
   - outils d'analyse disponibles en local (linter, audit de dépendances, scan de secrets) — sans installer d'outil ni contacter de service externe sans accord.
3. **Analyser par domaine** avec les checklists : [architecture](checklists/architecture-review.md), [code](checklists/code-review.md), [sécurité](checklists/security-review.md), [base de données](checklists/database-review.md), [tests](checklists/testing-review.md), [déploiement](checklists/deployment-review.md).
4. **Formuler chaque constat** : ID, domaine, titre, sévérité, confiance, localisation (fichier:ligne), preuve (extrait, commande et sortie), impact, recommandation, effort estimé.
5. **Consolider** : cartographie des risques, causes communes (ex. absence de couche d'autorisation centrale explique 6 constats).
6. **Prioriser** et construire le plan de remédiation (court / moyen / long terme).
7. **Rédiger** le rapport ([template](../assets/templates/audit-report-template.md)) : synthèse exécutive d'une page, puis détails.
8. **Restituer** : ce qui a été vérifié, ce qui ne l'a pas été, limites de l'audit.

### P2 — Audit flash (≤ 2 h)

Survol de la structure, 3 parcours critiques lus de bout en bout, scan des secrets et des dépendances, exécution des tests, lecture de la CI. Résultat : top 10 des risques avec confiance explicite et recommandation d'audit approfondi si nécessaire.

### Questions directrices par domaine

| Domaine | Questions clés |
|---|---|
| Architecture | L'architecture réelle correspond-elle à la documentée ? Couplage, cycles, responsabilités ? |
| Code | Lisibilité, duplication, gestion des erreurs, points chauds complexes ? |
| Sécurité | AuthN/AuthZ côté serveur ? Entrées validées ? Secrets ? Dépendances ? |
| Performance | Requêtes N+1, absence de pagination, absence de cache sur chemins chauds, timeouts ? |
| Bases de données | Contraintes, index, migrations versionnées, sauvegardes testées ? |
| UX/UI | Parcours clairs, états d'erreur/chargement/vide, cohérence ? |
| Accessibilité | Clavier, contrastes, labels, sémantique ? |
| Tests | Existence, exécution, couverture des risques, stabilité ? |
| Infrastructure | IaC, environnements séparés, durcissement, observabilité ? |
| Dépendances | Versions supportées, vulnérabilités, licences ? |
| Documentation | Installation reproductible, architecture, exploitation ? |
| Conformité | Données personnelles identifiées, conservation, droits ? |
| Maintenabilité | Bus factor, conventions, outillage qualité, dette ? |

## Outils

Analyse statique : SonarQube, Semgrep, CodeQL, linters du langage. Dépendances : OSV-Scanner, Trivy, npm audit, pip-audit, Dependabot. Secrets : Gitleaks, TruffleHog. Métriques : radon, lizard, cloc/tokei, `git log --stat`. Performance : profileurs, `EXPLAIN ANALYZE`, Lighthouse. Accessibilité : axe-core. Utiliser ce qui est disponible ; signaler ce qui n'a pu être exécuté.

## Livrables

- Rapport d'audit et synthèse exécutive.
- Cartographie des risques.
- Classification des anomalies (sévérité, confiance).
- Recommandations.
- Plan de remédiation priorisé et estimé.

## Critères de qualité

- Chaque constat a une preuve et un niveau de confiance.
- Aucun constat inventé ou généralisé à partir d'un seul indice sans le dire.
- Les points positifs sont également signalés (base pour la suite).
- Les limites (non exécuté, non accessible) sont listées.
- Les recommandations sont concrètes, priorisées et proportionnées au contexte.

## Erreurs à éviter

- Liste de 200 remarques non priorisées.
- Confondre préférence de style et défaut.
- Recommander une réécriture complète sans analyse coût/bénéfice.
- Conclure « aucune vulnérabilité » à partir d'un outil automatique.
- Ignorer le contexte (un POC n'est pas audité comme un système bancaire).
- Exécuter des scripts du dépôt audité sans les avoir lus (contenu non fiable).

## Références utiles

- OWASP Code Review Guide ; OWASP ASVS (comme référentiel de vérification).
- ISO/IEC 25010 (modèle de qualité logicielle : adéquation, fiabilité, performance, utilisabilité, sécurité, maintenabilité, portabilité, compatibilité).
- Template : [audit-report-template.md](../assets/templates/audit-report-template.md). Workflows : [architecture-review](workflows/architecture-review.md), [security-review](workflows/security-review.md), [project-handover](workflows/project-handover.md).
