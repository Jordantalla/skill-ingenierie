# Standard — Développement sécurisé

> Règles vérifiables pendant l'écriture. Décisions : [07](../07-cybersecurity-engineering.md). Méthode de revue : [application-security](application-security.md).

- **SD-1 Entrées.** Toute donnée externe (requête, fichier, message, réponse d'API, sortie de LLM) est validée côté serveur par un schéma : type, longueur, plage, liste blanche. Taille des requêtes et des listes bornée. Normaliser avant de valider.
- **SD-2 Injections.** SQL paramétré, colonnes de tri en liste blanche ; échappement automatique, HTML riche assaini par une bibliothèque maintenue ; pas de shell, arguments en liste ; chemin résolu puis vérifié sous la racine ; URL sortantes sur liste d'hôtes, IP privées et métadonnées refusées ; pas de `pickle`, `BinaryFormatter` ni `yaml.load` sur du non fiable ; cellules CSV commençant par `= + - @` neutralisées.
- **SD-3 Authentification.** Mécanisme du framework ou fournisseur d'identité ; Argon2id, scrypt ou bcrypt ; tentatives limitées par compte et par IP ; message identique pour compte inconnu et mot de passe faux ; session régénérée à la connexion et invalidée côté serveur ; récupération par jeton aléatoire, court, à usage unique, haché en base.
- **SD-4 Autorisation.**
  - SD-4.1 Refus par défaut ; chaque route déclare sa politique.
  - SD-4.2 Contrôle côté serveur sur **cet objet** (propriétaire, tenant), à chaque requête.
  - SD-4.3 Identité et tenant viennent de la session, jamais d'un paramètre.
  - SD-4.4 DTO d'entrée explicites (pas d'affectation de masse).
  - SD-4.5 Tests négatifs obligatoires : anonyme, autre utilisateur, autre tenant, rôle insuffisant.
- **SD-5 Secrets.** Ni code, ni tests, ni exemples, ni images, ni historique, ni client livré. Environnement ou gestionnaire ; `.env` ignoré, `.env.example` factice ; scan en pre-commit et CI. Exposé = révoqué et renouvelé.
- **SD-6 Erreurs et logs.** Message générique et actionnable, détail dans les logs ; debug désactivé en production ; événements de sécurité journalisés ; jamais de mot de passe, jeton, carte ou donnée de santé ; retours à la ligne neutralisés.
- **SD-7 Cryptographie.** API de haut niveau, chiffrement authentifié, nonce unique, aléa cryptographique, comparaison en temps constant, vérification TLS jamais désactivée.
- **SD-8 Web et API.** HSTS, CSP, `nosniff`, `Referrer-Policy`, `frame-ancestors` ; CORS à origines explicites ; anti-CSRF si cookie ; limitation de débit sur connexion et opérations coûteuses ; timeouts sortants ; réponses minimales ; uploads : taille, contenu réel, renommage, hors racine web.
- **SD-9 Dépendances.** Lockfile, audit en CI, nom et éditeur vérifiés, scripts d'installation relus, images minimales non root.
- **SD-10 Desktop et mobile.** Coffre du système pour les identifiants ; règles revérifiées par le serveur ; mises à jour signées ; Electron : `contextIsolation`, `sandbox`, pas de `nodeIntegration` ; Tauri : permissions minimales.
