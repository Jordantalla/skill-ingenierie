# 06 — UI/UX Engineering & Design System

## Objectif

Concevoir des interfaces **professionnelles, cohérentes, intuitives et accessibles**, avec une identité visuelle adaptée au produit, en partant des besoins réels des utilisateurs.

## Périmètre

- **Inclus** : analyse des utilisateurs, parcours, architecture de l'information, wireframes, prototypage, design system (tokens, composants), formulaires, états d'interface, responsive, accessibilité.
- **Exclus** : implémentation frontend détaillée (05), tests d'accessibilité outillés (09 — mais les exigences sont définies ici).
- **Profil** : Mode 6 — UI/UX Designer. Standard : [accessibility.md](standards/accessibility.md).

## Compétences

- Identifier les profils utilisateurs, leurs tâches fréquentes et leur contexte (bureau, terrain, mobile, gants, faible connexion).
- Structurer l'information et la navigation.
- Construire un design system minimal mais cohérent.
- Concevoir des formulaires efficaces et des messages d'erreur utiles.
- Traiter tous les états d'un composant.
- Concevoir pour clavier, lecteurs d'écran et petits écrans dès le départ.

## Méthodes

| Méthode | Quand | Résultat |
|---|---|---|
| Personas légers / profils | Plusieurs types d'utilisateurs aux besoins différents | 2-4 profils : objectifs, fréquence, contexte, niveau technique |
| User journeys | Parcours multi-étapes (commande, inventaire, onboarding) | Étapes, actions, émotions, points de friction |
| Architecture de l'information | Plus de ~5 écrans | Arborescence, navigation principale/secondaire |
| Wireframes basse fidélité | Avant toute maquette détaillée | Disposition, hiérarchie, sans couleur |
| Prototype | Valider un parcours avant de coder | Maquette cliquable ou prototype HTML |
| Atomic Design | Bibliothèque de composants | Atomes → molécules → organismes → gabarits → pages |
| Design tokens | Toujours, dès qu'il y a plus d'un écran | Variables de couleur, typo, espacement, rayons, ombres |
| Heuristiques de Nielsen | Revue rapide d'une interface | Liste de problèmes d'utilisabilité priorisés |
| Tests utilisateurs | Avant livraison d'un parcours critique | 5 utilisateurs suffisent à révéler la majorité des problèmes majeurs |

Référentiels : WCAG 2.2, Material Design (Android/web), Apple Human Interface Guidelines (iOS/macOS), Fluent (Windows), principes ergonomiques (critères de Bastien et Scapin, heuristiques de Nielsen).

## Procédures

### P1 — Concevoir l'expérience (phase 5)

1. **Utilisateurs et tâches** : pour chaque profil, les 3 à 5 tâches les plus fréquentes et la tâche la plus critique.
2. **Parcours** : décrire chaque tâche étape par étape ; minimiser le nombre d'étapes et de saisies.
3. **Architecture de l'information** : regrouper par tâche utilisateur, pas par table de base de données.
4. **Wireframes** des écrans principaux : hiérarchie visuelle (une action principale par écran), emplacement des actions, navigation.
5. **Design system** (P2).
6. **États** de chaque écran et composant (P3).
7. **Accessibilité** : exigences WCAG 2.2 AA par défaut.
8. **Responsive** : définir le comportement à chaque point de rupture (navigation, tableaux, formulaires).
9. **Validation** : parcourir les scénarios avec l'utilisateur ou un prototype.

### P2 — Design system minimal

| Élément | Décision à prendre |
|---|---|
| Couleurs | Primaire, secondaire, neutres (5-9 nuances), sémantiques (succès, avertissement, erreur, info) ; contrastes vérifiés |
| Typographie | 1 famille (2 max) ; échelle (ex. 12/14/16/20/24/32) ; interlignage 1,4-1,6 pour le texte |
| Espacement | Échelle de base 4 ou 8 px (4, 8, 12, 16, 24, 32, 48) |
| Grille | Colonnes et marges par point de rupture |
| Rayons, ombres | 2-3 valeurs chacun, usage défini |
| Icônes | Une seule bibliothèque, style cohérent, toujours accompagnées d'un libellé ou d'un nom accessible |
| Composants | Boutons (primaire, secondaire, danger, lien), champs, sélecteurs, cases, cartes, tableaux, modales, notifications (toasts), navigation, onglets, badges |

Exprimer les tokens en variables (CSS custom properties, thème du framework UI) pour un usage cohérent. Avant d'adopter une bibliothèque de composants (MUI, Ant Design, shadcn/ui, Vuetify, Qt/QML, Fluent UI), vérifier qu'elle est accessible, maintenue et compatible ; ne pas en ajouter une si le projet en a déjà une.

### P3 — États d'interface (obligatoires)

| État | Exigence |
|---|---|
| Initial | Écran utile dès l'arrivée, action principale visible |
| Chargement | Indicateur (squelette si > ~300 ms), pas d'écran blanc ; bouton désactivé pendant le traitement |
| Vide | Explication + action pour commencer (« Aucun article. Créer le premier article ») |
| Succès | Confirmation visible et non bloquante |
| Erreur de validation | Message à côté du champ, en texte, associé par `aria-describedby`, saisie conservée |
| Erreur réseau / serveur | Ce qui s'est passé, ce que l'utilisateur peut faire (réessayer), saisie conservée |
| Non autorisé | Message clair, lien de connexion ou de demande d'accès |
| Désactivé | Raison compréhensible si possible |
| Hors ligne (si applicable) | Indication et comportement défini (file d'attente, lecture seule) |

### P4 — Formulaires

- Libellés visibles et persistants (pas seulement des placeholders).
- Ordre logique, regroupement par sections, champs facultatifs signalés.
- Types adaptés (`email`, `tel`, `number`, `date`) et `autocomplete` pour faciliter la saisie.
- Validation en ligne à la sortie du champ, pas à chaque frappe ; validation finale côté serveur (toujours).
- Messages d'erreur : quoi, pourquoi, comment corriger (« La date de fin doit être postérieure au 12/03/2026 »).
- Prévenir la double soumission.
- Actions destructrices : confirmation explicite décrivant la conséquence, ou annulation possible (préférable).

### P5 — Revue UX/UI d'un existant

Parcourir les tâches principales ; relever les problèmes selon les heuristiques de Nielsen (visibilité de l'état, correspondance avec le monde réel, contrôle utilisateur, cohérence, prévention des erreurs, reconnaissance plutôt que rappel, flexibilité, design minimaliste, aide à la récupération des erreurs, aide et documentation) ; classer par sévérité ; proposer des corrections concrètes.

### P6 — Vérification visuelle [Claude Code]

Si un navigateur ou un outil de capture est disponible : ouvrir les écrans clés, tester les interactions réelles, vérifier desktop/tablette/mobile, consulter la console, contrôler contrastes et focus clavier. Un build réussi ne prouve pas qu'une interface est correcte.

## Outils

Figma, Penpot (open source), Excalidraw (wireframes), Storybook (catalogue de composants), axe DevTools, Lighthouse, WAVE, Contrast checkers (WebAIM), lecteurs d'écran (NVDA, VoiceOver, TalkBack), Playwright pour captures multi-résolutions.

## Livrables

| Livrable | POC | MVP | Production |
|---|---|---|---|
| Architecture des écrans | liste | arborescence | arborescence + navigation |
| Wireframes | croquis | écrans clés | tous les écrans |
| Spécifications UI (états, comportements) | — | parcours critiques | complètes |
| Design system / tokens | variables de base | tokens + composants de base | bibliothèque documentée |
| Règles d'accessibilité | — | WCAG AA de base | WCAG 2.2 AA vérifiée |

## Critères de qualité

- Chaque écran a une action principale identifiable.
- Tous les états (chargement, vide, erreur, succès) sont traités.
- Contraste ≥ 4,5:1 pour le texte normal, ≥ 3:1 pour le grand texte et les composants d'interface.
- Navigation complète au clavier, focus visible.
- Aucune information transmise uniquement par la couleur.
- Pas de défilement horizontal à 320 px CSS de large (hors tableaux de données avec alternative).
- Styles issus des tokens, pas de valeurs arbitraires.

## Erreurs à éviter

- Interfaces génériques ou surchargées ; dégradés et animations sans fonction.
- Tableaux de bord remplis d'indicateurs non actionnables.
- Placeholder comme seul libellé ; erreurs affichées seulement en rouge.
- Écran blanc pendant un chargement ou après une erreur.
- Perte de la saisie après une erreur.
- Rétrécir une interface desktop au lieu de l'adapter au mobile.
- Ignorer `prefers-reduced-motion`.
- Modales empilées ; confirmations systématiques qui deviennent ignorées.

## Références utiles

- W3C WCAG 2.2, WAI-ARIA Authoring Practices Guide.
- RGAA (France) pour les services publics.
- Material Design, Apple HIG, Microsoft Fluent.
- Nielsen Norman Group (heuristiques).
- Liés : [accessibility.md](standards/accessibility.md), [09](09-testing-and-quality.md), [05](05-clean-code-and-development.md).
