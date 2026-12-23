# Standard — Documentation

> Démarche : [13](../13-technical-documentation.md).

- **DOC-1 Fond.** Seulement ce qui existe, sinon « Prévu » ; commandes testées, sinon `Non vérifié` ; public indiqué ; valeurs factices évidentes (`example.com`, `<VOTRE_CLE>`), jamais de secret, d'IP interne ni de donnée personnelle.
- **DOC-2 Forme.** Markdown, un seul `#`, sommaire au-delà de ~100 lignes ; blocs de code avec langage et sans invite `$` ; diagrammes en texte ; documents formels : version, date, auteur, statut.
- **DOC-3 Affirmations.** Statuts du skill uniquement ; un résultat cite sa preuve ; une information réglementaire, sa source et sa date ; hypothèses regroupées.
- **DOC-4 Cycle de vie.** Mise à jour dans la même PR ; date de dernière vérification sur les procédures ; obsolète supprimé ou remplacé par un lien.

| Document | Contenu minimal |
|---|---|
| README | but, prérequis, installation, configuration, lancement, tests, licence |
| ADR | contexte, décision, alternatives, conséquences, statut, date |
| Exigences | contexte, acteurs, glossaire, exigences et critères, ENF chiffrées, hypothèses, hors périmètre |
| Spécification technique | C4, composants, données, interfaces, sécurité, déploiement, décisions |
| API | authentification, endpoints, schémas, erreurs, exemples, versions |
| Runbook | symptôme, impact, diagnostic, actions, retour arrière, escalade, vérification |
| Rapport de tests | périmètre, environnement, commandes, résultats, anomalies, non testé |
| Audit | synthèse, périmètre, méthode, constats, recommandations, limites |
