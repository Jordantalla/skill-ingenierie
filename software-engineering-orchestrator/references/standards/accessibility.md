# Standard — Accessibilité

> Cible par défaut : **WCAG 2.2 AA**. RGAA pour les services publics français, directive (UE) 2019/882 pour certains produits privés : applicabilité à vérifier ([08](../08-compliance-and-privacy.md)). Conception : [06](../06-ui-ux-engineering.md).

- **AC-1 Structure.** HTML natif avant ARIA (`button`, pas de `div` cliquable) ; un `h1`, titres sans saut ; `lang` ; titre de page unique. Desktop et mobile : propriétés d'accessibilité du framework renseignées.
- **AC-2 Clavier.** Tout est utilisable au clavier, sans piège ; focus visible et non masqué (2.4.11) ; lien d'évitement ; modale : focus déplacé, contenu, rendu, Échap.
- **AC-3 Perception.** Contraste 4,5:1 (texte), 3:1 (grand texte et composants) ; jamais la couleur seule ; `alt` informatif ou vide ; zoom 200 % et 320 px sans défilement horizontal ; sous-titres.
- **AC-4 Formulaires.** Libellé visible associé ; erreur en texte, liée (`aria-describedby`, `aria-invalid`) et annoncée ; `autocomplete` ; pas de ressaisie (3.3.7) ; connexion compatible avec le collage et les gestionnaires de mots de passe (3.3.8).
- **AC-5 Interaction.** Cibles ≥ 24×24 px (2.5.8), 44×44 conseillé sur mobile ; alternative au glisser-déposer (2.5.7) ; `prefers-reduced-motion` ; avertissement avant expiration ; `role="status"` pour les messages d'état.
- **AC-6 Vérifier.** Outil automatique (axe, Lighthouse), **puis** clavier, lecteur d'écran et zoom : l'automatique ne trouve qu'une partie des problèmes, et un score de 100 n'est pas une conformité. Une déclaration exige un audit selon le référentiel applicable.
