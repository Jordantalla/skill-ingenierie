# 02 — Exigences

## Objectif

Transformer un besoin flou en exigences vérifiables et traçables.

## Règles

- **Recueil** : problème et manière de faire actuelle, opération typique étape par étape, données et conservation, rôles (qui voit, crée, modifie, supprime, valide), exceptions (« et si… ? »), volumes, hors-ligne, intégrations. Sans réponse : hypothèse par défaut, notée.
- **Une exigence** : ID stable (`EX-F-012`, `EX-NF-003`, `EX-C-001` pour la conformité), une seule chose vérifiable, priorité MoSCoW, source, critère d'acceptation.
- **Critère d'acceptation** : observable, binaire, indépendant de l'implémentation ; le cas nominal **et** au moins un cas d'erreur. Format Gherkin si utile.
- **Exigence non fonctionnelle : toujours un chiffre.** « Rapide » → « 95 % des recherches < 500 ms avec 50 000 articles ». « Respecte le RGPD » → « données purgées 3 ans après la dernière commande ». Bannir *simple, robuste, sécurisé, intuitif* sans métrique.
- **Écrire le besoin, pas la solution** : « temps de réponse < 200 ms », pas « utiliser Redis ».
- **Ne pas inventer de besoin métier** : le proposer comme suggestion.
- **Contradiction** (ex. conservation illimitée et minimisation) : la signaler, proposer des arbitrages, faire décider.
- Règles à combinaisons multiples : table de décision. Workflow métier : états, transitions, rôles.

Oublis fréquents : rôles et permissions, cas d'erreur, annulations, exigences non fonctionnelles.

## Livrables

- [Spécification](../assets/templates/requirements-specification.md) : contexte, acteurs, glossaire, exigences, règles métier, hypothèses, hors périmètre. Une liste suffit pour un POC.
- Production et au-delà : matrice exigence → composant → test → statut.

Liés : [01](01-project-management.md), [08](08-compliance-and-privacy.md), [09](09-testing-and-quality.md).
