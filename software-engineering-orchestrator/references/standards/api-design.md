# Standard — Conception d'API

> Règles par défaut pour les API HTTP/REST, avec notes pour GraphQL, gRPC, WebSockets et événements. Sécurité : [secure-development.md](secure-development.md) et OWASP API Security Top 10.

## API-1 Choix du style

| Style | Quand |
|---|---|
| REST/JSON | Défaut : ressources CRUD, clients variés, cache HTTP |
| GraphQL | Clients multiples aux besoins de données très différents ; agrégation de sources |
| gRPC | Communication interne service-à-service, performance, contrats stricts |
| WebSockets / SSE | Temps réel serveur → client (SSE si unidirectionnel) |
| Événements (AsyncAPI) | Intégration asynchrone, découplage |

## API-2 Ressources et méthodes (REST)

- API-2.1 Noms pluriels, sans verbe : `/articles`, `/articles/{id}`, `/articles/{id}/mouvements`.
- API-2.2 Méthodes : GET (lecture, sûre), POST (création, action), PUT (remplacement idempotent), PATCH (modification partielle), DELETE (idempotent).
- API-2.3 Actions métier non CRUD : sous-ressource ou POST explicite (`POST /commandes/{id}/annulation`).
- API-2.4 Pas de données sensibles dans l'URL (journalisées partout) : jetons, mots de passe, données personnelles.

## API-3 Codes et erreurs

| Code | Usage |
|---|---|
| 200 / 201 (+ `Location`) / 204 | Succès |
| 400 | Requête mal formée / validation |
| 401 | Non authentifié |
| 403 | Authentifié mais non autorisé (ou 404 pour ne pas révéler l'existence) |
| 404 | Ressource inexistante |
| 409 | Conflit d'état (doublon, version) |
| 422 | Règle métier violée (si le projet distingue de 400) |
| 429 | Limite de débit (+ `Retry-After`) |
| 500 / 503 | Erreur serveur / indisponibilité temporaire |

- API-3.1 Format d'erreur unique, de préférence **RFC 9457 (Problem Details)** : `type`, `title`, `status`, `detail`, `instance`, + `errors` par champ pour la validation.
- API-3.2 Jamais de stack trace, SQL ou chemin interne dans la réponse ; un identifiant de corrélation permet de retrouver le log.

## API-4 Contrats

- API-4.1 Spécification OpenAPI 3.x (ou schéma GraphQL / proto) versionnée dans le dépôt.
- API-4.2 Schémas d'entrée stricts (types, formats, longueurs, `additionalProperties: false` si pertinent).
- API-4.3 DTO de sortie explicites : jamais l'entité de base complète.
- API-4.4 Dates ISO 8601 en UTC avec `Z` ou décalage ; montants en chaîne décimale ou entiers en centimes + devise.

## API-5 Collections

- API-5.1 Pagination obligatoire (curseur pour les grands volumes, offset/limit sinon) avec taille maximale imposée.
- API-5.2 Filtres et tris par paramètres sur liste blanche.
- API-5.3 Réponses de liste avec métadonnées (curseur suivant, total si peu coûteux).

## API-6 Fiabilité

- API-6.1 Idempotence : PUT/DELETE par nature ; POST critique (paiement, commande) avec en-tête `Idempotency-Key`.
- API-6.2 Concurrence optimiste : `ETag` + `If-Match`, ou champ `version` → 409/412 en cas de conflit.
- API-6.3 Timeouts côté serveur et client ; limites de taille de requête.
- API-6.4 Webhooks : signature HMAC vérifiée, horodatage contre le rejeu, retries avec backoff, idempotence côté récepteur.

## API-7 Sécurité (rappel OWASP API Top 10)

- API-7.1 Autorisation au niveau de l'objet (BOLA) et de la propriété (mass assignment, exposition excessive) pour chaque endpoint.
- API-7.2 Authentification standard (OAuth 2.0/OIDC, sessions, clés API hachées en base avec portée limitée).
- API-7.3 Rate limiting et quotas ; protection des flux métier sensibles contre l'automatisation abusive.
- API-7.4 CORS restrictif ; HTTPS uniquement.
- API-7.5 Inventaire des endpoints et versions ; retrait des anciennes versions.
- API-7.6 Appels sortants vers des API tierces : réponses validées comme des entrées non fiables.

## API-8 Versionnement

- API-8.1 Évolutions compatibles (ajout de champ optionnel, nouvel endpoint) sans changement de version.
- API-8.2 Changement incompatible ⇒ nouvelle version majeure (`/v2/` ou en-tête), ancienne version dépréciée avec date de fin annoncée.
- API-8.3 Les clients doivent ignorer les champs inconnus (tolérance).

## API-9 GraphQL, gRPC, temps réel — points spécifiques

- GraphQL : limites de profondeur et de complexité, pagination, désactiver l'introspection en production si l'API n'est pas publique, autorisation dans les résolveurs (pas seulement à l'entrée), batching (DataLoader) contre le N+1.
- gRPC : deadlines systématiques, codes de statut appropriés, TLS/mTLS entre services.
- WebSockets : authentification à la connexion, vérification de l'origine, autorisation par message/canal, limites de débit et de taille.

## Vérification

Tests de contrat (Schemathesis, Pact), tests d'autorisation négatifs par endpoint, revue de la spécification OpenAPI, DAST en environnement de test.
