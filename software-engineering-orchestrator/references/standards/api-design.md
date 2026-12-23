# Standard — Conception d'API

> Sécurité : [application-security](application-security.md), OWASP API Security Top 10. REST/JSON par défaut ; GraphQL si les clients ont des besoins très différents ; gRPC en interne ; SSE ou WebSocket pour le temps réel.

- **API-1 Contrat.** OpenAPI 3.x (ou schéma GraphQL, proto) versionné dans le dépôt et comparé au comportement réel. DTO d'entrée stricts et DTO de sortie explicites, jamais l'entité de base.
- **API-2 Ressources.** Noms pluriels sans verbe ; action métier en `POST /commandes/{id}/annulation`. Aucune donnée sensible dans l'URL.
- **API-3 Erreurs.** Un seul format, **RFC 9457 (Problem Details)** avec les erreurs par champ et un identifiant de corrélation ; ni trace, ni SQL. 401 non authentifié, 403 interdit (ou 404 pour ne pas révéler l'existence), 409 conflit, 429 avec `Retry-After`.
- **API-4 Formats.** Dates ISO 8601 avec fuseau ; montants en décimal (chaîne) ou en centimes, avec devise.
- **API-5 Listes.** Pagination obligatoire avec taille maximale imposée ; curseur pour les grands volumes ; filtres et tris en liste blanche.
- **API-6 Fiabilité.** `Idempotency-Key` sur tout POST critique (paiement, commande) ; concurrence optimiste (`ETag`/`If-Match` ou `version`) ; timeouts et limites de taille. Webhooks émis : signés, horodatés, réessayés avec backoff.
- **API-7 Sécurité.** Autorisation par objet et par propriété sur chaque endpoint ; limitation de débit ; CORS restrictif ; clés d'API hachées en base et à portée limitée ; réponses d'API tierces validées ; anciennes versions inventoriées et retirées.
- **API-8 Versions.** Ajout compatible : pas de nouvelle version. Incompatible : version majeure, dépréciation datée de l'ancienne.
- **API-9 Spécificités.** GraphQL : profondeur et coût limités, autorisation dans les résolveurs, batching. gRPC : deadlines, mTLS. WebSocket : `Origin`, autorisation par message, limites de débit.

Vérifier : tests de contrat, tests négatifs d'autorisation par endpoint.
