# Modèle de menace — [Système / fonctionnalité]

| Version | Date | Auteur | Statut |
|---|---|---|---|
| 0.1 | AAAA-MM-JJ | | Brouillon |

> Instructions : méthode STRIDE ([07](../../references/07-cybersecurity-engineering.md#modèle-de-menace)) ; ajouter LINDDUN si données personnelles, OWASP LLM si IA. Exemple : [threat-model-example.md](../../references/examples/threat-model-example.md).

## 1. Périmètre

- Inclus : [...]
- Exclus : [...]
- Hypothèses de sécurité : [ex. l'hébergeur assure la sécurité physique]

## 2. Actifs

| Actif | Classification | Impact si compromis (C/I/D/T) |
|---|---|---|
| | | |

## 3. Diagramme de flux de données

```mermaid
flowchart LR
    subgraph Z1["Zone non fiable"]
        A[Acteur]
    end
    subgraph Z2["Zone application"]
        P[Processus]
    end
    subgraph Z3["Zone données"]
        D[(Stockage)]
    end
    A -- "flux (TB1)" --> P --> D
```

| Frontière | Entre | Contrôles attendus |
|---|---|---|
| TB1 | | |

## 4. Points d'entrée

| Point d'entrée | Authentification | Rôles autorisés | Données reçues |
|---|---|---|---|
| | | | |

## 5. Menaces

| ID | Élément | STRIDE | Menace (scénario) | V (1-5) | I (1-5) | Risque | Contrôle | Vérification | Statut |
|---|---|---|---|---|---|---|---|---|---|
| T01 | | | | | | | | | |

## 6. Risques résiduels

| ID | Risque | Décision (accepter / réduire / transférer) | Accepté par | Date |
|---|---|---|---|---|
| | | | | |

## 7. Plan de vérification

- [Tests automatisés liés aux menaces]
- [Outils : SAST, SCA, secret scanning, DAST]

## 8. Révision

Revoir lors de : nouvelle fonctionnalité exposée, nouveau flux de données, nouvelle intégration, incident.
