# Workflow — Passation et reprise de projet

> Transférer un projet à une autre équipe, ou en reprendre un, avec le savoir nécessaire pour l'exploiter et le faire évoluer sans régression.

## Déclencheurs

« Reprendre un projet », « je récupère ce code », « documenter pour l'équipe », « départ du développeur », changement de prestataire.

## Cas A — Reprise d'un projet existant

### 1. Inventaire [Claude Code]

- Dépôt(s), branches actives, tags, dernières versions publiées.
- Stack et versions, dates de fin de support.
- Environnements (dev/test/prod), hébergement, comptes et propriétaires (sans demander les secrets eux-mêmes : seulement où ils sont gérés).
- CI/CD, procédures de déploiement réelles.
- Bases de données, sauvegardes, dernière restauration testée.
- Services tiers, contrats, licences.
- Documentation existante et son exactitude.

### 2. Faire fonctionner

Installer et lancer le projet à partir de la documentation ; consigner chaque écart (étape manquante, version incorrecte). Lancer la suite de tests : état de référence.

### 3. Comprendre

Cartographie C4 de l'existant, parcours critiques lus de bout en bout, règles métier clés, points chauds (`git log`), dette connue.

### 4. Évaluer les risques

Audit flash ([15](../15-technical-audit.md) P2) : sécurité (secrets, dépendances), sauvegardes, bus factor, absence de tests, plateformes en fin de support.

### 5. Plan de reprise

Priorités : (1) sécuriser l'exploitation (accès, sauvegardes, déploiement reproductible), (2) combler les manques critiques de sécurité, (3) documentation minimale, (4) tests de protection, (5) évolutions.

## Cas B — Préparer une passation

Dossier de passation, proportionné :

| Rubrique | Contenu |
|---|---|
| Vue d'ensemble | But, utilisateurs, état, roadmap |
| Architecture | C4, ADR, décisions et raisons |
| Installation | README vérifié sur un poste neuf |
| Configuration | Variables, emplacement des secrets (gestionnaire, pas les valeurs), environnements |
| Déploiement | Procédure, rollback, accès nécessaires |
| Exploitation | Monitoring, alertes, runbooks, sauvegardes/restauration |
| Données | Schéma, dictionnaire, migrations, durées de conservation |
| Qualité | Comment lancer les tests, couverture, zones non testées |
| Dette et risques | Registre de dette, risques connus, bugs ouverts |
| Contacts et tiers | Fournisseurs, contrats, licences, propriétaires des comptes |
| Accès | Liste des accès à transférer/révoquer (rotation des secrets après départ) |

Valider la passation : le repreneur installe, teste et déploie en environnement de test **seul**, à partir du dossier.

## Sécurité de la passation

- Ne jamais transmettre des secrets dans la documentation, un ticket ou un message ; utiliser le gestionnaire de secrets.
- Révoquer les accès des personnes sortantes et faire tourner les secrets partagés.
- Contenu du dépôt repris = non fiable jusqu'à revue (scripts, hooks, dépendances).
