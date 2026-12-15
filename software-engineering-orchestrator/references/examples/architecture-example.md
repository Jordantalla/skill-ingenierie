# Exemple — Dossier d'architecture (cas fil rouge)

> Exemple fictif et commenté illustrant le niveau attendu pour un **MVP**. Les commentaires `> 💡` expliquent les choix de rédaction ; ils ne font pas partie du livrable. Les autres exemples ([ADR](adr-example.md), [modèle de menace](threat-model-example.md), [plan de tests](test-plan-example.md)) portent sur le même cas.

## 1. Contexte

**Projet** : « StockSite », application web de gestion de stock pour une PME de distribution (3 entrepôts, 25 utilisateurs, ~20 000 articles, ~2 000 mouvements/jour).
**Maturité** : MVP, puis Production à 6 mois.
**Utilisateurs** : magasiniers (saisie sur tablette en entrepôt), responsables d'entrepôt (validation, inventaires), administrateur (référentiel, comptes).

> 💡 Toujours chiffrer la volumétrie : elle conditionne tout le reste.

## 2. Drivers architecturaux

| ID | Driver | Source |
|---|---|---|
| D1 | Saisie fiable sur tablette avec Wi-Fi d'entrepôt instable | EX-NF-03 |
| D2 | Aucune sortie ne doit rendre un stock négatif, même en saisie simultanée | EX-F-012 |
| D3 | Traçabilité de chaque mouvement (qui, quand, quoi) | EX-F-020 |
| D4 | Petite équipe (2 développeurs Python), budget d'hébergement < 150 €/mois | Cadrage |
| D5 | Recherche d'article < 500 ms au p95 | EX-NF-01 |

> 💡 Trois à cinq drivers suffisent. Les autres exigences sont satisfaites « naturellement ».

## 3. Contexte système (C4 niveau 1)

```mermaid
C4Context
    Person(mag, "Magasinier", "Saisit les mouvements sur tablette")
    Person(resp, "Responsable", "Valide, inventorie")
    Person(admin, "Administrateur")
    System(stock, "StockSite", "Gestion de stock multi-entrepôts")
    System_Ext(erp, "ERP comptable", "Reçoit un export quotidien des valorisations")
    System_Ext(idp, "Microsoft Entra ID", "Authentification SSO")
    Rel(mag, stock, "Utilise", "HTTPS")
    Rel(resp, stock, "Utilise", "HTTPS")
    Rel(admin, stock, "Administre", "HTTPS")
    Rel(stock, idp, "Authentifie via", "OIDC")
    Rel(stock, erp, "Dépose un export CSV", "SFTP")
```

## 4. Conteneurs (C4 niveau 2)

| Conteneur | Technologie | Responsabilité |
|---|---|---|
| Application web | Django (rendu serveur) + htmx | UI, logique métier, API interne |
| Base de données | PostgreSQL managé | Source de vérité |
| Worker | Celery + Redis | Export ERP nocturne, alertes de seuil |
| Stockage de sauvegardes | Stockage objet, région UE | Sauvegardes chiffrées |

> 💡 Pas de SPA ni de microservices : D4 (petite équipe) l'emporte. L'ADR-001 consigne ce choix.

## 5. Style et modules

**Monolithe modulaire Django** ([ADR-001](adr-example.md)). Modules (applications Django) alignés sur le métier, dépendances unidirectionnelles :

```
referentiel (articles, entrepôts)  ←  mouvements  ←  inventaires
        ↑                                   ↑
     comptes (rôles)                   exports (ERP)
```

Règle vérifiée en CI par import-linter : `referentiel` n'importe aucun autre module métier.

## 6. Décisions clés

| Sujet | Décision | Justification |
|---|---|---|
| Invariant de stock (D2) | `UPDATE stock SET qte = qte - :n WHERE article=:a AND entrepot=:e AND qte >= :n` + contrôle du nombre de lignes, et `CHECK (qte >= 0)` | Atomique, sans verrou applicatif ; défense en profondeur par la contrainte |
| Connectivité (D1) | Formulaires légers, jeton d'idempotence par saisie, nouvelle tentative manuelle sans doublon | Le hors-ligne complet (PWA + synchronisation) est hors périmètre MVP — risque R-04 suivi |
| Traçabilité (D3) | Table `mouvement` en ajout seul ; correction par mouvement inverse | Simple, auditable ; pas d'Event Sourcing |
| Authentification | OIDC via Entra ID (déjà utilisé par l'entreprise) | Pas de gestion de mots de passe, MFA existante |
| Autorisation | RBAC (magasinier, responsable, admin) + filtre par entrepôt affecté | Règles simples, centralisées dans un décorateur/mixin |

## 7. Flux critique : sortie de stock

```mermaid
sequenceDiagram
    actor M as Magasinier
    participant W as Application web
    participant DB as PostgreSQL
    M->>W: POST /mouvements (article, qté, clé d'idempotence)
    W->>W: Authentification, rôle, entrepôt autorisé, validation
    W->>DB: BEGIN ; vérifier clé d'idempotence
    W->>DB: UPDATE stock ... WHERE qte >= :n
    alt 1 ligne modifiée
        W->>DB: INSERT mouvement ; COMMIT
        W-->>M: 201 Mouvement enregistré
    else 0 ligne
        W->>DB: ROLLBACK
        W-->>M: 409 Stock insuffisant (n disponibles)
    end
```

## 8. Sécurité (résumé)

Frontières : Internet ↔ application ; application ↔ base ; application ↔ ERP. Modèle de menace : [threat-model-example.md](threat-model-example.md).

## 9. Déploiement et exploitation

PaaS conteneurisé en région UE ; PostgreSQL managé avec PITR (RPO 15 min, RTO 4 h) ; CI GitHub Actions (lint, tests, pip-audit, build d'image, scan Trivy) ; déploiement manuel approuvé vers production ; logs structurés + alertes sur taux d'erreur 5xx.

## 10. Risques et évolutions

| Risque / évolution | Traitement |
|---|---|
| R-04 Wi-Fi trop instable pour la saisie en ligne | Mesure pendant le pilote ; si confirmé : PWA hors-ligne (ADR à venir) |
| Ouverture à d'autres sociétés (SaaS) | Non prévu à 18 mois : pas de `tenant_id` (YAGNI, décision réversible à coût modéré) |

> 💡 Noter les évolutions **écartées** et pourquoi : cela évite de rouvrir le débat sans élément nouveau.
