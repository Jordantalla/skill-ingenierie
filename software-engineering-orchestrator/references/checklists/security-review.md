# Checklist — Revue de sécurité

> Usage : phase 8 ou [workflow de revue de sécurité](../workflows/security-review.md). Statuts : C · NC · PC · NV · NA. Les lignes ⚠ sont **critiques** : une ligne ⚠ en NC bloque la mise en production. Une checklist remplie n'est pas une certification. Règles détaillées : [secure-development.md](../standards/secure-development.md).

## Secrets et configuration

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| SR-01 ⚠ | Aucun secret dans le dépôt ni son historique (scan exécuté) | | |
| SR-02 ⚠ | Aucun secret dans le frontend, l'app mobile ou les images | | |
| SR-03 | Secrets gérés par variables d'environnement / gestionnaire ; `.env.example` factice | | |
| SR-04 ⚠ | Mode debug et pages d'erreur détaillées désactivés en production | | |
| SR-05 | En-têtes de sécurité HTTP configurés ; CORS restrictif | | |
| SR-06 | TLS partout ; vérification des certificats jamais désactivée | | |

## Authentification et sessions

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| SR-10 ⚠ | Mots de passe hachés (Argon2id/scrypt/bcrypt) ou fournisseur d'identité | | |
| SR-11 | Limitation des tentatives ; messages non énumérants | | |
| SR-12 | MFA pour les comptes à privilèges | | |
| SR-13 | Sessions : régénération, expiration, révocation, cookies HttpOnly/Secure/SameSite | | |
| SR-14 | Récupération de compte sûre (jeton unique, court, haché) | | |
| SR-15 | JWT/OIDC : signature, `iss`, `aud`, `exp` vérifiés ; algorithme fixé | | |

## Autorisation

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| SR-20 ⚠ | Autorisation vérifiée côté serveur sur chaque route/commande (refus par défaut) | | |
| SR-21 ⚠ | Contrôle de propriété/tenant sur chaque accès à un objet (pas d'IDOR) | | |
| SR-22 | Identité et tenant issus de la session, jamais d'un paramètre client | | |
| SR-23 | Pas d'affectation de masse (DTO d'entrée explicites) | | |
| SR-24 | Tests négatifs d'autorisation présents et passants | | |

## Entrées et injections

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| SR-30 ⚠ | Requêtes SQL/NoSQL paramétrées partout | | |
| SR-31 | Entrées validées côté serveur (schéma, longueurs, listes blanches) | | |
| SR-32 | Sorties encodées (XSS) ; pas de HTML brut non assaini | | |
| SR-33 ⚠ | Pas de commande shell construite avec une entrée | | |
| SR-34 | Chemins de fichiers contrôlés (path traversal) | | |
| SR-35 | Pas de désérialisation de format exécutable sur données non fiables | | |
| SR-36 | URL sortantes contrôlées (SSRF) | | |
| SR-37 | Uploads : taille, type et contenu vérifiés ; stockage hors racine web | | |
| SR-38 | Protection CSRF si authentification par cookie | | |
| SR-39 | Redirections sur liste blanche | | |

## Données et confidentialité

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| SR-40 | Données sensibles identifiées et chiffrées si nécessaire | | |
| SR-41 ⚠ | Aucun mot de passe, token ou donnée sensible dans les logs | | |
| SR-42 | Réponses API minimales (pas d'entités complètes) | | |
| SR-43 | Messages d'erreur génériques côté utilisateur | | |
| SR-44 | Rétention et suppression des données implémentées si données personnelles | | |

## Dépendances et chaîne d'approvisionnement

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| SR-50 | Lockfile présent ; versions épinglées | | |
| SR-51 ⚠ | Audit de vulnérabilités exécuté ; aucune critique exploitable non traitée | | |
| SR-52 | Dépendances maintenues ; inutilisées supprimées | | |
| SR-53 | Images conteneur minimales, non root, scannées | | |
| SR-54 | Actions CI tierces épinglées ; token CI à permissions minimales | | |

## Disponibilité et opérations

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| SR-60 | Rate limiting sur authentification et opérations coûteuses | | |
| SR-61 | Limites de taille de requête et pagination | | |
| SR-62 | Événements de sécurité journalisés (connexions, refus, actions admin) | | |
| SR-63 | Alertes sur anomalies de sécurité | | |
| SR-64 | Procédure de réponse aux incidents définie | | |
| SR-65 | Sauvegardes protégées (hors ligne/immuables) | | |

## Spécifique IA / LLM (si applicable)

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| SR-70 | Contenus récupérés traités comme données (injection indirecte) | | |
| SR-71 ⚠ | Actions irréversibles ou externes soumises à confirmation humaine | | |
| SR-72 | Outils de l'agent à portée minimale ; arguments validés | | |
| SR-73 | Sorties du modèle encodées/validées avant usage | | |
| SR-74 | Droits d'accès appliqués dans la recherche RAG | | |
| SR-75 | Quotas et plafonds de coût | | |

## Synthèse

- Lignes ⚠ en NC : …
- Lignes NV (non vérifiées) et raison : …
- Risques résiduels acceptés (par qui) : …
