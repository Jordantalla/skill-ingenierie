# Standard — Documentation

> Règles de forme et de fond pour tout document produit par le skill. Démarche : [13-technical-documentation.md](../13-technical-documentation.md).

## DOC-1 Principes

- DOC-1.1 **Exactitude** : ne documenter que ce qui existe ; ce qui est prévu est marqué « Prévu » ou « Non implémenté ».
- DOC-1.2 **Vérifiabilité** : commandes testées ; sinon marquées « non vérifié ».
- DOC-1.3 **Public explicite** : chaque document indique pour qui il est écrit.
- DOC-1.4 **Proportionnalité** : le plus court document qui répond au besoin.
- DOC-1.5 **Pas de secret** : valeurs factices évidentes (`example.com`, `changeme`, `<VOTRE_CLE>`), jamais de vraie clé, adresse IP interne ou donnée personnelle.

## DOC-2 Forme

- DOC-2.1 Markdown, un `#` par document, hiérarchie de titres sans saut.
- DOC-2.2 Sommaire pour les documents de plus de ~100 lignes.
- DOC-2.3 Phrases courtes, voix active, vocabulaire du glossaire du projet.
- DOC-2.4 Tableaux pour les comparaisons et les listes structurées ; listes numérotées pour les procédures.
- DOC-2.5 Blocs de code avec langage indiqué ; commandes copiables (pas d'invite `$` dans le bloc).
- DOC-2.6 Diagrammes en texte (Mermaid/PlantUML) versionnés ; légende si les symboles ne sont pas évidents.
- DOC-2.7 Liens relatifs internes vérifiés.
- DOC-2.8 Métadonnées en tête des documents formels : version, date, auteur, statut (brouillon / validé), historique.

## DOC-3 Contenu minimal par type

| Document | Sections obligatoires |
|---|---|
| README | But, prérequis, installation, configuration, lancement, tests, licence |
| ADR | Contexte, décision, alternatives, conséquences, statut, date |
| Spécification d'exigences | Contexte, acteurs, glossaire, EF avec critères, ENF chiffrées, hypothèses, hors périmètre |
| Spécification technique | Architecture (C4), composants, données, interfaces, sécurité, déploiement, décisions |
| Documentation API | Authentification, endpoints, schémas, erreurs, exemples, versionnement |
| Runbook | Symptôme, impact, diagnostic, actions, retour arrière, escalade, vérification |
| Rapport de tests | Périmètre, environnement, commandes, résultats chiffrés, anomalies, non testé |
| Rapport d'audit | Synthèse, périmètre, méthode, constats (preuve, sévérité, confiance), recommandations, limites |

## DOC-4 Statuts et affirmations

- DOC-4.1 Les contrôles utilisent exclusivement : Conforme / Non conforme / Partiellement conforme / Non vérifié / Non applicable.
- DOC-4.2 Toute affirmation de résultat cite sa preuve (commande, rapport, date).
- DOC-4.3 Les informations réglementaires indiquent leur source et leur date.
- DOC-4.4 Les hypothèses sont regroupées et identifiées.

## DOC-5 Cycle de vie

- DOC-5.1 La documentation est mise à jour dans la même PR que le changement de comportement.
- DOC-5.2 Les procédures d'exploitation portent la date de dernière vérification.
- DOC-5.3 Les documents obsolètes sont supprimés ou marqués « Obsolète » avec lien vers le remplaçant.
