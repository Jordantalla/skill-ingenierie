# 06 — UI/UX

## Objectif

Des interfaces claires, cohérentes et accessibles, conçues à partir des tâches réelles. Critères : [accessibility](standards/accessibility.md).

## Règles

- **Partir des 3 à 5 tâches fréquentes** et de la plus critique ; organiser la navigation par tâche, pas par table de base. Une action principale par écran.
- **Design system avant le deuxième écran** : couleurs sémantiques, une famille typographique et son échelle, espacements sur base 4 ou 8 px, 2-3 rayons et ombres, une seule bibliothèque d'icônes. Tokens en variables, pas de valeurs arbitraires. Ne pas ajouter une bibliothèque de composants si le projet en a une.
- **Identité propre au produit** : éviter le rendu générique, les dégradés et animations sans fonction, les tableaux de bord d'indicateurs non actionnables.
- **Formulaires** : libellés visibles (pas seulement un placeholder), validation à la sortie du champ, **saisie conservée** après erreur, double soumission empêchée.
- **Messages d'erreur** : ce qui s'est passé, pourquoi, quoi faire (« La date de fin doit être postérieure au 12/03/2026 »).
- **Action destructrice** : annulation possible de préférence, sinon confirmation décrivant la conséquence.
- **Responsive** : adapter navigation, tableaux et formulaires, pas seulement rétrécir ; pas de défilement horizontal à 320 px.

## États à traiter pour chaque écran

Initial · chargement (jamais d'écran blanc) · **vide** (explication + première action) · succès · erreur de validation · erreur réseau (réessayer) · non autorisé · désactivé · traitement en cours · hors ligne si applicable.

## Vérification [Claude Code]

Si un navigateur est disponible : ouvrir les écrans clés, tester les interactions, desktop et mobile, clavier et focus, contrastes, console. Un build réussi ne prouve rien sur l'interface ; sans contrôle visuel, le statut est `Non vérifié`.

## Livrables

| POC | MVP | Production |
|---|---|---|
| liste d'écrans | parcours, écrans clés, tokens, états des parcours critiques | + composants documentés, WCAG 2.2 AA vérifiée |
