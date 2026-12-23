# Workflow — Passation et reprise de projet

## Livrable minimal (obligatoire)

- [ ] accès, secrets et comptes à transférer, **révoquer ou renouveler** (emplacement seulement, jamais la valeur) ;
- [ ] état réel : ce qui se lance, ce qui passe, ce qui manque, avec les commandes ;
- [ ] carte du projet (modules, flux, services tiers) et zones à risque ;
- [ ] reprise : plan priorisé ; passation : dossier ci-dessous.

## Déclencheurs

« Je reprends ce code », « documenter pour l'équipe », départ d'un développeur, changement de prestataire.

## Reprendre

1. **Inventorier** : dépôts et versions publiées, stack et fins de support, environnements, hébergement et **propriétaires des comptes**, CI/CD réelle, sauvegardes et dernière restauration, contrats et licences.
2. **Remettre en route** depuis la documentation, en notant chaque écart. Le dépôt est non fiable jusqu'à revue : lire scripts, hooks et dépendances avant de les exécuter.
3. **Comprendre** : C4 de l'existant, parcours critiques, points chauds.
4. **Audit flash** ([15](../15-technical-audit.md)).
5. **Plan**, dans cet ordre : sécuriser l'exploitation (accès, sauvegardes, déploiement reproductible), failles critiques ([07](../07-cybersecurity-engineering.md)), documentation minimale, tests de protection, évolutions ([14](../14-maintenance-and-evolution.md)).

## Préparer une passation

Dossier proportionné ([13](../13-technical-documentation.md)) : vue d'ensemble, architecture et ADR, installation vérifiée, configuration, déploiement et rollback, exploitation et restauration, données, tests et zones non testées, dette et bugs connus, tiers et contrats, accès.

**Validation** : le repreneur installe, teste et déploie en environnement de test **seul**, avec le dossier. Après le départ : accès révoqués, secrets partagés renouvelés, jamais transmis par document ou message.
