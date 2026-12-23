# Workflow — Revue de sécurité

> Ce n'est pas un test d'intrusion : aucun test actif sur un système sans autorisation écrite et périmètre défini.

## Livrable minimal (obligatoire)

- [ ] périmètre examiné, ce qui ne l'a pas été, et confirmation qu'aucun test actif non autorisé n'a eu lieu ;
- [ ] **diagramme de flux** (Mermaid) avec **frontières de confiance** ;
- [ ] menaces **STRIDE** pertinentes, rattachées aux éléments du diagramme (une ligne par menace réelle, pas six par élément) ; vie privée et LLM si concernés ;
- [ ] **matrice d'accès** par point d'entrée ([application-security](../standards/application-security.md) AS-1) ;
- [ ] constats triés par sévérité, avec preuve (fichier:ligne), **confiance** (Confirmé / Probable / Possible), scénario, correction et test ;
- [ ] chaînes d'attaque possibles, 3 à 5 priorités ;
- [ ] [checklist de sécurité](../checklists/security-review.md) : lignes ⚠ et lignes `Non vérifié`.

Question sur un extrait isolé : répondre directement (faille, exploitation, correction, test), sans ce livrable.

## Déclencheurs

« Risques de sécurité », « mon appli est-elle sécurisée ? », « vulnérabilités », avant une mise en production.

## Étapes

1. **Cadrer** : code, configuration ou conception ; exposition ; données et rôles ; niveau ASVS visé.
2. **Modéliser** : actifs, points d'entrée, flux, frontières. Méthode : [07](../07-cybersecurity-engineering.md), [template](../../assets/templates/threat-model-template.md).
3. **Examiner** [Claude Code], par rendement décroissant :
   1. secrets (historique Git compris) et dépendances vulnérables, avec les outils déjà présents ;
   2. autorisation : matrice AS-1 ;
   3. entrées vers fonctions dangereuses : AS-2 ;
   4. logique métier et concurrence : AS-3 ;
   5. surfaces spécifiques présentes : AS-4 ;
   6. authentification, configuration, logs, réponses trop riches.
   Aucun outil installé ni code envoyé à un tiers sans accord.
4. **Qualifier** (AS-5) : tenter de réfuter chaque constat ; une faille sans chemin d'exploitation plausible est basse ou informative.
5. **Restituer** ([template](../../assets/templates/audit-report-template.md)). Écrire « aucune vulnérabilité critique identifiée dans le périmètre examiné », jamais « l'application est sécurisée ».
6. **Corriger, si demandé** (AS-6). Secret exposé : rotation nécessaire, le retrait de Git ne suffit pas.

Données personnelles : compléter avec [08](../08-compliance-and-privacy.md).
