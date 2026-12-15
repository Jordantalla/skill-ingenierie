# Standard — Accessibilité

> Cible par défaut : **WCAG 2.2 niveau AA**. En France, les services publics (et certaines entreprises) relèvent du RGAA ; certains produits et services privés relèvent de la directive (UE) 2019/882 (European Accessibility Act) — applicabilité à vérifier ([08](../08-compliance-and-privacy.md)). Conception : [06-ui-ux-engineering.md](../06-ui-ux-engineering.md).

## Les 4 principes (POUR)

Perceptible · Utilisable (Operable) · Compréhensible · Robuste.

## AC-1 Structure et sémantique

- AC-1.1 HTML sémantique : `header`, `nav`, `main`, `footer`, `button` (pas de `div` cliquable), `a` pour la navigation.
- AC-1.2 Un `h1` par page, hiérarchie de titres sans saut.
- AC-1.3 Attribut `lang` sur la page.
- AC-1.4 Titres de page uniques et descriptifs.
- AC-1.5 ARIA seulement si aucun élément natif ne convient (« pas d'ARIA vaut mieux qu'un mauvais ARIA ») ; suivre l'ARIA Authoring Practices Guide pour les composants complexes.
- AC-1.6 Applications desktop/mobiles : renseigner les propriétés d'accessibilité du framework (noms accessibles Qt `accessibleName`, `AutomationProperties` WPF, `contentDescription` Android, `accessibilityLabel` iOS/React Native, `Semantics` Flutter).

## AC-2 Clavier et focus

- AC-2.1 Toute fonctionnalité utilisable au clavier, sans piège.
- AC-2.2 Ordre de tabulation logique.
- AC-2.3 Focus toujours visible, non masqué par des éléments collants (WCAG 2.2 : 2.4.11).
- AC-2.4 Lien d'évitement vers le contenu principal.
- AC-2.5 Modales : focus déplacé dans la modale, piégé tant qu'elle est ouverte, rendu à l'élément déclencheur à la fermeture, fermeture par Échap.

## AC-3 Perception

- AC-3.1 Contraste : texte normal ≥ 4,5:1 ; grand texte (≥ 24 px, ou ≥ 18,66 px gras) ≥ 3:1 ; composants d'interface et graphiques ≥ 3:1.
- AC-3.2 L'information n'est jamais transmise par la seule couleur (ajouter icône, texte, motif).
- AC-3.3 Textes alternatifs pour les images informatives ; `alt=""` pour les décoratives.
- AC-3.4 Contenu lisible à 200 % de zoom et en reflow à 320 px CSS sans défilement horizontal.
- AC-3.5 Sous-titres pour les vidéos, transcription pour l'audio.

## AC-4 Formulaires

- AC-4.1 Chaque champ a un libellé associé (`label for`/`id`), visible.
- AC-4.2 Erreurs identifiées en texte, associées au champ (`aria-describedby`, `aria-invalid`), et annoncées (zone `aria-live` ou focus sur le résumé d'erreurs).
- AC-4.3 Instructions et formats attendus indiqués avant la saisie.
- AC-4.4 `autocomplete` sur les champs de données personnelles.
- AC-4.5 Pas de saisie redondante d'une information déjà fournie dans le même processus (WCAG 2.2 : 3.3.7).
- AC-4.6 Authentification sans test cognitif obligatoire (copier-coller autorisé, gestionnaires de mots de passe compatibles — WCAG 2.2 : 3.3.8).

## AC-5 Interaction

- AC-5.1 Cibles tactiles d'au moins 24×24 px CSS (WCAG 2.2 : 2.5.8), 44×44 recommandé sur mobile.
- AC-5.2 Alternative à toute action par glisser-déposer (WCAG 2.2 : 2.5.7).
- AC-5.3 Respect de `prefers-reduced-motion` ; pas de clignotement > 3 fois/s.
- AC-5.4 Délais ajustables ou désactivables ; pas d'expiration de session sans avertissement.
- AC-5.5 Messages d'état (succès, chargement) annoncés aux technologies d'assistance sans prise de focus (`role="status"`).

## AC-6 Vérification

| Méthode | Ce qu'elle détecte | Limite |
|---|---|---|
| Outils automatiques (axe-core, Lighthouse, Pa11y, WAVE) | Contrastes, attributs manquants, structure | ~30 à 40 % des problèmes seulement |
| Navigation clavier complète | Pièges, ordre, focus visible | Manuel |
| Lecteur d'écran (NVDA, VoiceOver, TalkBack) | Noms, rôles, annonces | Manuel, nécessite une pratique |
| Zoom 200 % / 400 % et 320 px | Reflow, chevauchements | Manuel |

Un score Lighthouse de 100 ne signifie pas « conforme ». Une déclaration de conformité exige un audit sur un échantillon de pages selon le référentiel applicable.

## Statut

Chaque critère contrôlé reçoit un statut du skill (Conforme / Non conforme / Partiellement conforme / Non vérifié / Non applicable).
