# Conventions pour les diagrammes

Les diagrammes sont écrits **en texte** (Mermaid par défaut, PlantUML si nécessaire) pour être versionnés, relus en PR et maintenus avec le code.

## Choisir le diagramme

| Besoin | Diagramme | Mermaid |
|---|---|---|
| Système et acteurs | C4 Contexte | `C4Context` |
| Applications, bases, files | C4 Conteneurs | `C4Container` |
| Interaction dans le temps (auth, paiement) | Séquence | `sequenceDiagram` |
| Processus, flux de données, frontières de confiance | Flowchart avec `subgraph` | `flowchart LR` |
| Modèle de données | Entité-relation | `erDiagram` |
| Modèle du domaine | Classes | `classDiagram` |
| Cycle de vie (commande, ticket) | États | `stateDiagram-v2` |
| Planning | Gantt | `gantt` |
| Processus métier détaillé | BPMN | outil BPMN (bpmn.io, Camunda Modeler) — export SVG versionné |

## Règles

1. Un diagramme = une question ; au-delà de ~15 éléments, découper.
2. Titre et légende explicites ; nommer les flux (protocole, données).
3. Représenter les frontières de confiance dans les diagrammes de flux utilisés pour la sécurité.
4. Cohérence avec le code : un diagramme faux est pire qu'aucun diagramme ; le mettre à jour dans la même PR.
5. Pas d'information sensible (IP internes, noms d'hôtes réels, identifiants).
6. Le support C4 de Mermaid est expérimental : si le rendu est insuffisant, utiliser C4-PlantUML ou un `flowchart` structuré.

## Exemples

Voir [architecture-example.md](../../references/examples/architecture-example.md) (C4, séquence) et [threat-model-example.md](../../references/examples/threat-model-example.md) (flux avec frontières).

Ce dossier peut accueillir des diagrammes réutilisables (`.mmd`, `.puml`) et leurs exports.
