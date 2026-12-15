# Exemple — Modèle de menace (STRIDE)

> Exemple fictif (cas fil rouge [StockSite](architecture-example.md)), niveau MVP. Template : [threat-model-template.md](../../assets/templates/threat-model-template.md). Méthode : [07](../07-cybersecurity-engineering.md) §C.

## 1. Périmètre

Application web StockSite, base PostgreSQL, worker d'export, flux vers l'ERP et le fournisseur d'identité. Hors périmètre : sécurité physique des entrepôts, postes de travail, ERP lui-même.

## 2. Actifs

| Actif | Sensibilité | Impact si compromis |
|---|---|---|
| Niveaux de stock et mouvements | Interne / intégrité critique | Erreurs de commande, fraude (vol masqué) |
| Valorisation des stocks (prix d'achat) | Confidentiel | Divulgation commerciale |
| Comptes utilisateurs (noms, emails pro) | Donnée personnelle | RGPD, usurpation |
| Identifiants SFTP de l'ERP | Secret | Accès à l'ERP |
| Disponibilité du service | — | Arrêt des expéditions |

## 3. Diagramme de flux et frontières de confiance

```mermaid
flowchart LR
    subgraph Internet["Zone non fiable : Internet / Wi-Fi entrepôt"]
        U[Navigateur tablette/PC]
    end
    subgraph App["Zone application (PaaS)"]
        W[Application web Django]
        K[Worker Celery]
        R[(Redis)]
    end
    subgraph Data["Zone données"]
        DB[(PostgreSQL)]
        S[(Sauvegardes)]
    end
    IDP[Entra ID]
    ERP[ERP - SFTP]
    U -- "HTTPS (TB1)" --> W
    W -- OIDC --> IDP
    W --> DB
    W --> R --> K
    K --> DB
    K -- "SFTP (TB3)" --> ERP
    DB -- "(TB2)" --> S
```

TB1 : Internet ↔ application · TB2 : application ↔ données · TB3 : application ↔ ERP.

## 4. Menaces

| ID | Élément | STRIDE | Menace | Vraisemb. | Impact | Risque | Contrôle | Statut |
|---|---|---|---|---|---|---|---|---|
| T01 | Connexion | S | Vol de session sur réseau Wi-Fi partagé | 2 | 4 | 8 | HTTPS + HSTS, cookies Secure/HttpOnly/SameSite, expiration 8 h | Prévu |
| T02 | POST /mouvements | T | Magasinier saisissant un mouvement sur un entrepôt non affecté | 3 | 4 | 12 | Contrôle serveur de l'affectation entrepôt (SD-4.2) + test négatif | Prévu |
| T03 | POST /mouvements | T | Double soumission sur réseau instable → double sortie | 4 | 3 | 12 | Clé d'idempotence unique en base | Prévu |
| T04 | Mouvements | R | Contestation d'un mouvement (« ce n'est pas moi ») | 3 | 3 | 9 | Mouvements en ajout seul avec utilisateur et horodatage serveur ; journal d'audit | Prévu |
| T05 | Liste des valorisations | I | Magasinier accédant aux prix d'achat via l'URL d'export | 3 | 3 | 9 | Autorisation par rôle sur la vue et l'export ; test négatif | Prévu |
| T06 | Recherche d'article | I/T | Injection SQL via le paramètre de tri | 2 | 5 | 10 | ORM + liste blanche des colonnes de tri | Prévu |
| T07 | Recherche | D | Requêtes de recherche coûteuses répétées | 2 | 3 | 6 | Pagination, longueur max, rate limiting | Prévu |
| T08 | Admin | E | Accès à l'admin Django par un non-admin | 2 | 5 | 10 | Rôle admin via groupe Entra ID, MFA imposée par l'IdP, URL admin non standard (complément, pas contrôle principal) | Prévu |
| T09 | Worker → ERP | I | Identifiants SFTP exposés dans le dépôt ou les logs | 2 | 4 | 8 | Gestionnaire de secrets, clé SSH dédiée à droits limités, Gitleaks en CI | Prévu |
| T10 | Sauvegardes | I/D | Sauvegardes lisibles ou supprimables en cas de compromission | 2 | 5 | 10 | Chiffrement, compte de sauvegarde distinct, rétention immuable | Prévu |
| T11 | Dépendances | T | Paquet vulnérable ou malveillant | 3 | 4 | 12 | Lockfile, pip-audit en CI, Dependabot | Prévu |

Échelle 1-5 ; risque = vraisemblance × impact ; ≥ 12 traité avant mise en production.

## 5. Risques résiduels

| ID | Risque résiduel | Décision | Par |
|---|---|---|---|
| RR-1 | Compromission d'un compte Entra ID d'un responsable (phishing) malgré la MFA | Accepté ; détection via journaux de connexion de l'IdP | Responsable SI |
| RR-2 | Fraude interne par saisie volontairement fausse | Réduit par inventaires tournants (processus métier) | Direction logistique |

## 6. Vérification

- Tests négatifs T02, T05, T08 dans la suite automatisée ([plan de tests](test-plan-example.md)).
- Test de concurrence T03 et invariant D2.
- Gitleaks + pip-audit en CI (T09, T11).
- Révision du modèle lors de chaque nouvelle fonctionnalité exposée.

> 💡 Un bon modèle de menace est **spécifique** (routes, rôles, données réels), relie chaque menace à un contrôle **vérifiable**, et assume des risques résiduels nommés et acceptés par une personne.
