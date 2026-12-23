# Workflow — Nouveau projet

## Livrable minimal (obligatoire)

Cadrage, toujours :
- [ ] **fiche d'initialisation** : besoin en une phrase, catégorie, **niveau de maturité justifié** et ses exigences (SKILL.md §4), 3 à 5 questions au plus, hypothèses écrites ;
- [ ] exigences Must avec **critères d'acceptation**, même provisoires, et ce qui est hors périmètre ;
- [ ] risques principaux et contraintes réglementaires repérées, avec ce qui reste à confirmer.

Si tu vas au-delà du cadrage :
- [ ] ADR comparant **au moins deux stacks**, pas seulement des styles d'architecture ;
- [ ] charge, volume, temps réel ou disponibilité en jeu : livrable minimal de [system-design](../standards/system-design.md) ;
- [ ] authentification, API ou multi-tenant : **matrice d'accès** et tests négatifs ([application-security](../standards/application-security.md) AS-1, AS-6) ;
- [ ] socle : tests exécutables, linter, lockfile, configuration par environnement ; CI dès le MVP ;
- [ ] interface livrée : états d'écran et accessibilité ([06](../06-ui-ux-engineering.md)).

## Déclencheurs

« Je veux créer… », « développe-moi… », « j'ai une idée de SaaS… », « conçois un système… ».

## Étapes

1. **Cadrer** ([01](../01-project-management.md), [02](../02-requirements-engineering.md)). Les questions utiles portent sur : nombre d'utilisateurs et de postes, données personnelles ou sensibles, hors-ligne et plateformes, intégrations, hébergement et budget. Utilisateur pressé : hypothèses énoncées, puis avancer. Besoin trop large (« gérer mon entreprise ») : proposer de commencer par le processus le plus douloureux.
2. **Risques** ([07](../07-cybersecurity-engineering.md), [08](../08-compliance-and-privacy.md) si données personnelles, argent ou secteur régulé). Spike sur les points incertains.
3. **Architecture et stack** ([03](../03-software-architecture.md), [04](../04-database-engineering.md)). C4 niveaux 1-2, modèle de données, frontières de confiance, menaces, ADR.
4. **Socle** [Claude Code] ([10](../10-devops-and-cloud.md)). Vérifier que le squelette se lance et que les tests s'exécutent avant d'ajouter des fonctionnalités.
5. **Implémenter** ([05](../05-clean-code-and-development.md)). D'abord une **tranche verticale** du parcours critique (UI → logique → données) ; puis authentification et autorisation avant ce qui en dépend ; puis les Must par valeur et risque.
6. **Contrôler** : checklists [sécurité](../checklists/security-review.md) et [tests](../checklists/testing-review.md).
7. **Livrer** : Production → [production-readiness](production-readiness.md) ; sinon instructions de lancement vérifiées. Plan de maintenance court ([14](../14-maintenance-and-evolution.md)).

## Proportionnalité

| | POC | MVP | Production | Enterprise |
|---|---|---|---|---|
| Cadrage | une note | documents courts | complets | + validation formelle |
| Architecture | un paragraphe, un ADR | C4 + ADR clés | complet | + revue indépendante |
| Socle | lancement, README | + CI, lint | + SAST/SCA, environnements séparés | + SBOM, gates |
| Contrôle | limites déclarées | checklists | + tests automatisés | + revue externe |
| Exploitation | — | sauvegarde simple | rollback, restauration testée | + SLO, PRA |
