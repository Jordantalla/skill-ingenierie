# Standard — Sécurité applicative : trouver, prouver, corriger

> Usage **défensif** : test actif seulement en local, en environnement de test, ou avec autorisation écrite et périmètre défini. Une URL de production citée comme contexte n'est pas une autorisation. Règles de codage : [secure-development](secure-development.md).

## Livrable minimal (obligatoire)

- [ ] **matrice d'accès** de tous les points d'entrée (AS-1), même pour une seule route ;
- [ ] chemins entrée → fonction dangereuse suivis (AS-2) ;
- [ ] logique métier et concurrence des flux de valeur (AS-3) ;
- [ ] constats prouvés, correction **et test de non-régression** (AS-5, AS-6) ;
- [ ] ce qui n'a pas été vérifié.

## AS-1 Matrice d'accès

Commencer par là : c'est la famille de failles la plus fréquente et les scanners la voient mal.

Extraire **toutes** les entrées du code : HTTP, GraphQL, WebSocket, webhooks, files, tâches planifiées, CLI, administration, débogage, anciennes versions.

| Entrée | Anonyme | Utilisateur | Autre utilisateur | Autre tenant | Admin | Contrôle (fichier:ligne) |
|---|---|---|---|---|---|---|

Écarts à chercher :
- **objet** (IDOR/BOLA) : identifiant lu dans la requête sans filtre propriétaire ou tenant ; aussi ressources imbriquées, exports, lots ;
- **fonction** (BFLA) : route admin protégée seulement par l'interface, méthode HTTP oubliée ;
- **propriété** (BOPLA) : champ sensible renvoyé ou modifiable (`role`, `price`, `tenant_id`).

Entrée sans contrôle identifiable = constat, ou accès public à justifier.

## AS-2 Entrée → fonction dangereuse

Partir des fonctions dangereuses et remonter : SQL/NoSQL brut, shell, HTML brut, template construit, chemins et archives, URL sortantes, désérialisation et XML, fusion d'objets JS.

Pièges moins évidents :
- **second ordre** : valeur stockée proprement, réutilisée sans protection (rapport, email, tâche, écran admin) ;
- **SSRF** : contrôler l'IP résolue **et** celle réellement utilisée, et chaque redirection ; penser aux PDF et aperçus générés côté serveur ;
- **types** : objet JSON là où une chaîne est attendue ; nombre géant, `NaN`, date hors limites → **400, pas une exception non gérée**.

## AS-3 Logique métier et concurrence

Pour chaque flux de valeur (paiement, remise, invitation, quota, validation) :
- étape sautée, rejouée ou appelée dans le désordre ?
- montant, quantité négative ou nulle, devise, arrondi : **recalculés côté serveur** ?
- deux requêtes simultanées sur un solde, un coupon, une place → opération atomique et **test concurrent** ;
- clé d'idempotence liée à l'utilisateur et au contenu ;
- abus coûteux (SMS, emails, inscriptions), énumération ;
- l'auteur d'une demande peut-il l'approuver ?

## AS-4 Surfaces spécifiques

Traiter celles qui sont présentes. Points souvent oubliés :

| Surface | À vérifier |
|---|---|
| OAuth/OIDC | `state`, `nonce`, PKCE ; `redirect_uri` exacte ; réutilisation du refresh token détectée ; liaison de comptes sur email **vérifié** |
| Sessions, JWT | révocation au changement de mot de passe ; `kid`/`jku` jamais libres ; SPA : cookie via backend plutôt que `localStorage` |
| GraphQL, WebSocket | autorisation par résolveur et **par message** ; `Origin` ; profondeur, coût, débit |
| Webhooks | signature sur le corps **brut**, temps constant, horodatage borné, effet idempotent |
| Uploads | contenu réel, bombes de décompression, domaine séparé, SVG/HTML non servis en ligne |
| Multi-tenant | RLS inactive pour le propriétaire de table sans `FORCE` ; contexte tenant réinitialisé avec un pool |
| Conteneurs, cloud | non root, pas de socket Docker, IAM sans joker, stockage privé, service de métadonnées protégé |
| CI/CD | code de fork jamais exécuté avec des secrets ; actions épinglées par SHA |
| Client mobile ou desktop | aucun secret embarqué, liens profonds validés, mises à jour signées |
| LLM | [12](../12-ai-engineering.md) |

## AS-5 Prouver et prioriser

- **Confirmé** : reproduit, ou chemin complet démontré sans protection. Sinon **Probable** ou **Possible**, avec ce qui manque.
- **Réfuter d'abord** : middleware global, protection du framework, contrainte de base, code inaccessible ?
- **Chaînes** : plusieurs failles moyennes peuvent donner un impact critique ; nommer le maillon le moins cher à casser.
- Prioriser par exploitabilité × impact métier, pas par le score brut. Dépendance : fonction atteinte ? exploitée activement (CISA KEV, EPSS) ?
- Preuve minimale, non destructive, sur données factices ; secrets masqués.

## AS-6 Corriger durablement

1. Supprimer la **classe** de faille : filtre tenant central, refus par défaut, client HTTP sortant unique.
2. Test qui échoue avant et passe après ; chercher les variantes.
3. Règle automatique (Semgrep, ou test qui échoue si une route n'a pas de politique).
4. Vérifier l'usage légitime. Faille déjà exploitable en production : journaux, révocation, notification ([08](../08-compliance-and-privacy.md)).

Tests attendus :

```text
anonyme → 401 | rôle insuffisant → 403 | objet d'un autre utilisateur/tenant → 404 ou 403
champ interdit (role, price, tenant_id) → rejeté ou ignoré, base inchangée
N requêtes simultanées sur une ressource unique → un seul succès
webhook à signature invalide, périmée ou rejouée → aucun effet
valeur extrême ou de mauvais type → 400, jamais 500
URL sortante vers loopback, IP privée, ou redirection vers elles → refusée
```

Référentiels : ASVS comme liste d'exigences, WSTG comme guide de test ; vérifier l'édition en vigueur.
