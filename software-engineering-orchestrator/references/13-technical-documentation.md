# 13 — Documentation

## Objectif

Le plus court document exact qui répond à la question d'un lecteur identifié. Forme et contenu minimal par type : [documentation-standards](standards/documentation-standards.md).

## Règles

- **Ne documenter que ce qui existe** ; le reste est marqué « Prévu ». S'appuyer sur le code et la spécification générée, pas sur des suppositions.
- **Commandes exécutées** sur un clone propre si possible, sinon marquées `Non vérifié`.
- **Dans le dépôt**, mise à jour dans la même PR que le comportement ; supprimer l'obsolète.
- **API** : partir de l'OpenAPI réelle ; par endpoint : rôle, authentification, permissions, schémas, exemples, erreurs, pagination, idempotence, limites. Comparer au comportement réel.
- **Runbook** : utilisable à 3 h du matin par quelqu'un qui ne connaît pas le code : symptôme, impact, diagnostic, actions, retour arrière, vérification, escalade.
- **Base** : diagramme ER et dictionnaire (type, contraintes, sensibilité, conservation).
- **CHANGELOG** : Keep a Changelog, versions SemVer.

## Livrables

| Niveau | Documents |
|---|---|
| POC | README |
| MVP | + configuration, architecture courte, ADR clés, API, ER, sauvegarde, CHANGELOG |
| Production | + exigences, guides utilisateur et administrateur, runbooks, restauration, SECURITY.md si public |
| Enterprise | + dossier d'exploitation, traçabilité |

Passation : [project-handover](workflows/project-handover.md).
