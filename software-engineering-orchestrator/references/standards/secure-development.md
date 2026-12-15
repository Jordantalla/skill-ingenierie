# Standard — Développement sécurisé

> Règles opérationnelles à appliquer pendant l'écriture du code. Justifications et menaces : [07-cybersecurity-engineering.md](../07-cybersecurity-engineering.md). Chaque règle est formulée pour être **vérifiable** en revue.

## SD-1 Entrées

- SD-1.1 Toute donnée externe (requête HTTP, fichier, variable d'environnement modifiable, message de file, réponse d'API tierce, sortie de LLM) est validée **côté serveur** : type, format, longueur, plage, valeurs autorisées.
- SD-1.2 Valider par liste blanche (ce qui est permis) plutôt que liste noire.
- SD-1.3 Utiliser une bibliothèque de validation de schéma (Pydantic, Zod, Bean Validation, FluentValidation, JSON Schema).
- SD-1.4 Limiter la taille des requêtes, des fichiers et des collections ; paginer toute liste.
- SD-1.5 Normaliser (Unicode, chemins) **avant** de valider.

## SD-2 Sorties et injections

- SD-2.1 SQL : requêtes paramétrées uniquement ; identifiants dynamiques (colonnes de tri) par liste blanche.
- SD-2.2 HTML : moteur de templates avec échappement automatique ; pas d'insertion HTML brute de données utilisateur ; si du HTML riche est requis, l'assainir avec une bibliothèque maintenue (par ex. DOMPurify en JavaScript, nh3 en Python, HtmlSanitizer en .NET — vérifier l'état de maintenance au moment du choix).
- SD-2.3 Commandes système : pas de shell ; arguments en liste ; liste blanche de commandes.
- SD-2.4 Chemins de fichiers : ne pas construire depuis l'entrée ; sinon résoudre et vérifier l'appartenance au répertoire autorisé.
- SD-2.5 URL sortantes (SSRF) : liste blanche d'hôtes ; refuser IP privées, loopback, link-local et métadonnées cloud ; pas de suivi de redirection non contrôlé.
- SD-2.6 Désérialisation : jamais de format exécutable (pickle, BinaryFormatter, sérialisation Java native, `yaml.load` non sûr) sur des données non fiables.
- SD-2.7 Encodage contextuel : HTML, attribut, JavaScript, URL, CSV (préfixer les cellules commençant par `= + - @` pour éviter l'injection de formules).

## SD-3 Authentification et sessions

- SD-3.1 Utiliser le mécanisme d'authentification du framework ou un fournisseur d'identité ; pas de protocole maison.
- SD-3.2 Hacher les mots de passe avec Argon2id, scrypt ou bcrypt.
- SD-3.3 Limiter les tentatives (par compte et par IP) ; messages identiques pour « utilisateur inconnu » et « mot de passe incorrect ».
- SD-3.4 Régénérer l'identifiant de session à la connexion et à l'élévation de privilège ; expiration d'inactivité et absolue ; déconnexion invalide côté serveur.
- SD-3.5 Cookies de session : `HttpOnly`, `Secure`, `SameSite=Lax` ou `Strict`.
- SD-3.6 Récupération de compte : jeton aléatoire à usage unique, durée courte, haché en base, ne révèle pas l'existence du compte.
- SD-3.7 MFA pour les comptes à privilèges.

## SD-4 Autorisation

- SD-4.1 Refus par défaut ; chaque route/commande déclare explicitement sa politique.
- SD-4.2 Vérifier l'autorisation côté serveur à chaque requête, y compris sur les ressources : l'utilisateur a-t-il le droit sur **cet** objet (propriétaire, tenant) ?
- SD-4.3 Le tenant/l'identité proviennent de la session ou du token validé, jamais d'un paramètre client.
- SD-4.4 Décision centralisée (middleware, guard, policy) plutôt que dispersée.
- SD-4.5 Tests négatifs obligatoires : non authentifié, autre utilisateur, autre tenant, rôle insuffisant.
- SD-4.6 Protection contre l'affectation de masse : DTO d'entrée explicites (pas de binding direct sur l'entité, pour éviter `role=admin`).

## SD-5 Secrets

- SD-5.1 Aucun secret dans le code, les tests, les exemples, la documentation, les images Docker ou l'historique Git.
- SD-5.2 Secrets via variables d'environnement ou gestionnaire de secrets ; `.env` dans `.gitignore` ; `.env.example` avec des valeurs factices.
- SD-5.3 Aucun secret dans le bundle frontend ou l'application mobile (tout ce qui est livré au client est public).
- SD-5.4 Secret scanning en pre-commit et en CI.
- SD-5.5 Secret exposé ⇒ **révocation et rotation** immédiates (le retirer de Git ne suffit pas).

## SD-6 Erreurs et journalisation

- SD-6.1 Messages d'erreur utilisateur génériques et actionnables ; détails techniques uniquement dans les logs.
- SD-6.2 Pas de mode debug ni de pages d'erreur détaillées en production.
- SD-6.3 Journaliser les événements de sécurité (authentification, refus d'accès, actions admin, modifications de droits).
- SD-6.4 Ne jamais journaliser : mots de passe, tokens, clés, numéros de carte, contenu de pièces d'identité, données de santé en clair.
- SD-6.5 Protéger contre l'injection de logs (neutraliser les retours à la ligne des valeurs utilisateur ; format structuré JSON).

## SD-7 Cryptographie

- SD-7.1 Bibliothèques éprouvées et API de haut niveau uniquement ; aucun algorithme maison.
- SD-7.2 AEAD (AES-GCM, ChaCha20-Poly1305) pour le chiffrement ; nonce jamais réutilisé avec la même clé.
- SD-7.3 CSPRNG pour tout jeton, identifiant de session, sel ou clé.
- SD-7.4 Ne jamais désactiver la vérification des certificats TLS.
- SD-7.5 Comparaisons de secrets en temps constant (`hmac.compare_digest`, `crypto.timingSafeEqual`).

## SD-8 Web et API

- SD-8.1 En-têtes de sécurité (HSTS, CSP, nosniff, Referrer-Policy, frame-ancestors).
- SD-8.2 CORS restrictif : origines explicites.
- SD-8.3 Protection CSRF pour l'authentification par cookie.
- SD-8.4 Rate limiting sur l'authentification, les opérations coûteuses et les API publiques.
- SD-8.5 Timeouts sur tous les appels sortants.
- SD-8.6 Réponses minimales : DTO de sortie, pas d'entités complètes.
- SD-8.7 Uploads : taille max, extension et type MIME **et** signature de contenu vérifiés, renommage, stockage hors racine web, téléchargement avec `Content-Disposition: attachment` si pertinent.

## SD-9 Dépendances et chaîne d'approvisionnement

- SD-9.1 Lockfile commité ; versions épinglées en production.
- SD-9.2 SCA en CI ; mises à jour de sécurité suivies (Dependabot/Renovate).
- SD-9.3 Vérifier le nom exact et l'éditeur d'un paquet avant ajout (typosquatting, dépendances inventées).
- SD-9.4 Ne pas exécuter de scripts d'installation non revus ; actions CI épinglées par SHA de commit pour les actions tierces.
- SD-9.5 Images conteneurs minimales, utilisateur non root, scannées.

## SD-10 Applications desktop et mobiles

- SD-10.1 Stocker les identifiants dans le coffre du système (Windows Credential Manager/DPAPI, macOS Keychain, libsecret, Android Keystore, iOS Keychain).
- SD-10.2 Ne pas faire confiance au client : toute règle de sécurité est revérifiée par le serveur.
- SD-10.3 Mises à jour signées et vérifiées.
- SD-10.4 Bases locales contenant des données sensibles : chiffrement (ex. SQLCipher) et protection de la clé.
- SD-10.5 Electron : `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`, pas de chargement de contenu distant non maîtrisé. Tauri : allowlist minimale des commandes.

## Vérification

| Contrôle | Méthode |
|---|---|
| SD-1, SD-2 | Revue de code + SAST + tests de cas malveillants |
| SD-3, SD-4 | Tests automatisés négatifs ; revue des politiques |
| SD-5 | Gitleaks/TruffleHog sur l'historique complet |
| SD-6 | Revue des logs générés lors des tests |
| SD-8 | Scan des en-têtes, DAST (ZAP) en environnement de test |
| SD-9 | Rapport SCA ; inspection du lockfile |

Statut de chaque contrôle selon l'échelle du skill : Conforme / Non conforme / Partiellement conforme / Non vérifié / Non applicable.
