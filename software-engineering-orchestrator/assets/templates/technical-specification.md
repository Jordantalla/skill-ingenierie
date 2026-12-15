# Spécification technique / Dossier d'architecture — [Nom du projet]

| Version | Date | Auteur | Statut |
|---|---|---|---|
| 0.1 | AAAA-MM-JJ | | Brouillon |

> Instructions : proportionner au niveau de maturité. Méthode : [03-software-architecture.md](../../references/03-software-architecture.md). Exemple : [architecture-example.md](../../references/examples/architecture-example.md).

## 1. Contexte et drivers architecturaux

| ID | Driver | Exigence source |
|---|---|---|
| D1 | | |

## 2. Contexte système (C4 niveau 1)

```mermaid
C4Context
    Person(user, "[Utilisateur]")
    System(sys, "[Système]")
    System_Ext(ext, "[Système externe]")
    Rel(user, sys, "[usage]")
    Rel(sys, ext, "[usage]")
```

## 3. Conteneurs (C4 niveau 2)

| Conteneur | Technologie (version) | Responsabilité | Données |
|---|---|---|---|
| | | | |

## 4. Style architectural et modules

- Style retenu : [...] — voir ADR-[n].
- Modules et dépendances autorisées : [...]

## 5. Données

- Modèle (diagramme ER) : [...]
- SGBD et justification : [...]
- Stratégie de migration : [...]
- Sauvegarde : RPO [...], RTO [...]

## 6. Interfaces

| Interface | Type (REST, événement, fichier) | Contrat (lien OpenAPI/AsyncAPI) | Authentification |
|---|---|---|---|
| | | | |

## 7. Flux critiques

[Diagrammes de séquence des flux : authentification, flux métier critiques]

## 8. Sécurité

- Frontières de confiance : [...]
- Authentification / autorisation : [...]
- Gestion des secrets : [...]
- Modèle de menace : [lien]

## 9. Résilience et performance

- Timeouts, retries, idempotence : [...]
- Scalabilité : [...]
- Objectifs (SLO) : [...]

## 10. Déploiement et exploitation

- Environnements : [...]
- Hébergement : [...]
- CI/CD : [...]
- Observabilité : [...]

## 11. Stack technique

| Composant | Choix | Version vérifiée (date, source) | Licence | Justification |
|---|---|---|---|---|
| | | | | |

## 12. Décisions (ADR)

| ADR | Titre | Statut |
|---|---|---|
| ADR-001 | | |

## 13. Risques techniques et dette assumée

| Risque / dette | Impact | Traitement |
|---|---|---|
| | | |
