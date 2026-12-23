# Workflow — Revue d'architecture

## Livrable minimal (obligatoire)

- [ ] diagramme C4 niveau 1-2 de l'**existant réel**, et écarts avec la documentation ;
- [ ] constats avec **preuve** (fichier:ligne, commande) et **confiance** (Confirmé / Probable / Possible) ;
- [ ] [checklist d'architecture](../checklists/architecture-review.md) appliquée ;
- [ ] pour chaque recommandation, **au moins deux options**, dont « ne rien changer » si pertinent ;
- [ ] question de charge ou de disponibilité : **estimation chiffrée**, premier goulot, tableau des pannes ([system-design](../standards/system-design.md) SYS-2, SYS-7) ;
- [ ] **mesures à faire avant tout changement lourd**, en tête du plan ;
- [ ] limites de la revue.

## Déclencheurs

« Audite l'architecture », « ça va tenir ? », « faut-il passer aux microservices ? », « analyse ce dépôt ».

## Étapes

1. **Cadrer** : objectif, ENF chiffrées, évolutions à 6-18 mois, équipe, budget. ENF inconnues : hypothèses explicites.
2. **Reconstituer** [Claude Code] : conteneurs, modules et dépendances réelles (imports), flux principaux, déploiement, points chauds (`git log`). La documentation se vérifie contre le code.
3. **Évaluer** avec la checklist et le module [03](../03-software-architecture.md) ; [04](../04-database-engineering.md) et [11](../11-performance-and-reliability.md) selon la question. Chercher aussi la **sur**-ingénierie.
4. **Recommander** : constat, impact, options, coût et risque, ordre. ADR proposés pour les décisions importantes.
5. **Restituer** ([template](../../assets/templates/audit-report-template.md)).

## Repères

- Un test de charge ou un profilage confirme le goulot avant toute migration, découpage ou nouvelle infrastructure. Les corrections locales sans risque (N+1, index manquant) peuvent passer avant.
- Microservices : seulement si des besoins de déploiement ou de montée en charge indépendants **et** plusieurs équipes existent. Sinon, renforcer le monolithe modulaire.
- Préférer l'extraction progressive à la réécriture.
