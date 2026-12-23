# 03 — Architecture

## Objectif

Choisir l'architecture la plus simple qui tient les exigences, et consigner pourquoi. Système à l'échelle : [system-design](standards/system-design.md).

## Règles

- **Partir de 3 à 5 drivers** : les exigences qui contraignent vraiment (hors-ligne, multi-tenant, 99,9 %, santé). Chaque choix structurant est relié à l'un d'eux.
- **Monolithe modulaire par défaut.** S'en écarter dans un ADR :

| Style | Condition nécessaire |
|---|---|
| Hexagonale, DDD tactique | domaine riche en règles et invariants |
| Microservices | plusieurs équipes autonomes, déploiement ou charge indépendants, observabilité en place |
| Événementiel | producteurs et consommateurs à découpler, cohérence à terme acceptée |
| Serverless | charge irrégulière, traitements courts |
| CQRS / Event Sourcing | lectures et écritures très asymétriques / historique intégral exigé |

- **Modules** alignés sur le métier, sans cycle ; un propriétaire unique par donnée ; pas de base partagée entre services « indépendants ».
- **Appels réseau** : timeout partout ; retry borné avec backoff et gigue, seulement si l'opération est idempotente.
- **Frontières de confiance** sur le schéma ; autorisation centralisée côté serveur ([07](07-cybersecurity-engineering.md)).

## Multi-tenant

| Isolation | Pour |
|---|---|
| Colonne `tenant_id` + Row-Level Security | nombreux petits clients (défaut) |
| Schéma par tenant | dizaines à centaines de clients, personnalisation |
| Base par tenant | clients exigeants ou réglementés |

Le tenant vient **toujours de l'identité authentifiée**, jamais d'un paramètre client ; il est appliqué par une couche centrale ; un test automatisé prouve qu'un tenant ne voit pas les données d'un autre.

## Choisir une stack

Comparer au moins deux options sur : adéquation aux drivers, compétences de l'équipe, maturité et support, écosystème, sécurité, coût, licence, pérennité. Vérifier versions et licences à la source. Points de départ, à confirmer :
- Desktop : PySide6 + SQLite, .NET (WPF, WinUI, Avalonia), Tauri pour une équipe web. Fichier SQLite partagé sur le réseau entre postes : à éviter, passer par un serveur ou une synchronisation.
- Web : Django, FastAPI, Spring Boot ou ASP.NET Core + PostgreSQL ; rendu serveur si l'interactivité est modérée.
- Mobile : Flutter ou React Native ; natif si besoins poussés.
- Un navigateur ne lit pas le disque de l'utilisateur sans son action : sélection de fichiers, File System Access API ou application desktop.

## Livrables

| | POC | MVP | Production |
|---|---|---|---|
| Schémas | croquis | C4 niveaux 1-2 | + séquences critiques, déploiement |
| ADR | un | décisions clés | toutes les structurantes |

[Spécification technique](../assets/templates/technical-specification.md) · [exemple](examples/architecture-example.md) · [ADR](../assets/templates/adr-template.md) · [checklist](checklists/architecture-review.md).
