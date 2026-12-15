# 07 — Cybersecurity Engineering

## Objectif

Intégrer la cybersécurité à **toutes** les phases du cycle de vie : analyser les risques, modéliser les menaces, concevoir des contrôles proportionnés, coder de manière sûre, vérifier, et préparer la détection et la réponse aux incidents.

## Périmètre

- **Inclus** : analyse de risques, threat modeling, exigences de sécurité, vulnérabilités applicatives, identité et contrôle d'accès, cryptographie, DevSecOps, sécurité opérationnelle.
- **Exclus** : qualification juridique (08), mais toute donnée personnelle déclenche aussi 08.
- **Profil** : Mode 4 — Security Engineer. Standard opérationnel : [secure-development.md](standards/secure-development.md). Workflow : [security-review.md](workflows/security-review.md).
- **Déclenchement obligatoire** : authentification, données sensibles ou personnelles, API exposée, upload de fichiers, paiement, multi-tenant, LLM/agents, exécution de commandes, intégrations externes.

## Compétences

### A. Analyse des risques

Identifier **actifs** (données, fonctions, réputation, disponibilité), **menaces** (qui, quelle motivation, quelle capacité), **vulnérabilités**, **impacts** (confidentialité, intégrité, disponibilité, traçabilité), **vraisemblance**, puis décider du **traitement** (réduire, éviter, transférer, accepter) et formaliser les **risques résiduels** et leur acceptation par un responsable identifié.

| Méthode | Quand |
|---|---|
| **EBIOS Risk Manager** (ANSSI) | Organisations françaises, projets publics/réglementés, besoin d'analyse par scénarios stratégiques et opérationnels |
| **ISO/IEC 27005** | Gestion des risques dans un SMSI ISO 27001 |
| **ISO 31000** | Cadre générique de management du risque |
| **NIST RMF (SP 800-37)** | Contexte américain/fédéral, systèmes à autoriser |
| **OCTAVE** | Auto-évaluation organisationnelle (moins utilisée aujourd'hui) |

Pour un MVP : une matrice probabilité × impact sur 10-15 menaces suffit. Pour Enterprise : méthode formelle et validation par le RSSI.

### B. Principes de développement sécurisé

| Principe | Application |
|---|---|
| Secure by Design | Menaces traitées dès la conception (frontières, flux) |
| Secure by Default | Configuration par défaut la plus sûre (debug off, comptes désactivés, ports fermés, MFA admin) |
| Defense in Depth | Validation + requêtes paramétrées + droits BD minimaux + WAF éventuel |
| Least Privilege | Comptes de service, tokens, rôles IAM, rôles BD au strict nécessaire |
| Zero Trust (si pertinent) | Authentifier et autoriser chaque requête, même interne ; pertinent en SI distribué, pas pour une app desktop locale |
| Fail Securely | Erreur ⇒ refus ; jamais d'accès par défaut |
| Minimiser la surface d'attaque | Supprimer endpoints, dépendances, ports et fonctionnalités inutilisés |

### C. Threat Modeling

Procédure en 4 questions (Threat Modeling Manifesto) : *Sur quoi travaille-t-on ? Qu'est-ce qui peut mal tourner ? Que fait-on contre ? Avons-nous bien travaillé ?*

**STRIDE** appliqué par élément du diagramme de flux :

| Menace | Propriété violée | Exemples | Contrôles typiques |
|---|---|---|---|
| **S**poofing | Authentification | vol de session, credential stuffing | MFA, rate limiting, sessions sûres |
| **T**ampering | Intégrité | modification de prix côté client, injection SQL | validation serveur, requêtes paramétrées, signatures |
| **R**epudiation | Non-répudiation | « je n'ai pas fait ce virement » | journal d'audit horodaté, inaltérable |
| **I**nformation disclosure | Confidentialité | IDOR, messages d'erreur verbeux, logs avec secrets | autorisation par ressource, erreurs génériques, chiffrement |
| **D**enial of service | Disponibilité | requêtes coûteuses, uploads énormes | quotas, limites de taille, timeouts, pagination |
| **E**levation of privilege | Autorisation | utilisateur qui appelle une route admin | contrôle d'accès côté serveur, deny by default |

Autres méthodes : **Attack Trees** (scénario d'attaque précis à décomposer), **PASTA** (orienté risque métier, 7 étapes, projets critiques), **LINDDUN** (menaces sur la vie privée : linkability, identifiability, non-repudiation, detectability, disclosure, unawareness, non-compliance), **analyse de surface d'attaque** (inventaire des points d'entrée).

Exemple complet : [threat-model-example.md](examples/threat-model-example.md). Template : [threat-model-template.md](../assets/templates/threat-model-template.md).

### D. Vulnérabilités applicatives

| Vulnérabilité (CWE) | Cause | Prévention | Vérification |
|---|---|---|---|
| Injection SQL (CWE-89) | concaténation dans une requête | requêtes paramétrées/ORM, liste blanche pour identifiants dynamiques | SAST, test avec `' OR '1'='1` |
| XSS (CWE-79) | sortie non encodée | échappement automatique des templates, éviter `innerHTML`/`dangerouslySetInnerHTML`/`v-html`, CSP | test avec `<script>`, en-têtes CSP |
| CSRF (CWE-352) | requête authentifiée par cookie forgée | jetons anti-CSRF, `SameSite=Lax/Strict`, vérification Origin | requête cross-site refusée |
| Broken Access Control (CWE-284/285) | contrôle absent ou côté client | autorisation serveur à chaque requête, deny by default | tests négatifs par rôle |
| IDOR (CWE-639) | accès par identifiant sans vérifier la propriété | filtrer par propriétaire/tenant, ou identifiants non prédictibles **en plus** du contrôle | test utilisateur A → ressource de B |
| Authentication failures (CWE-287) | mots de passe faibles, pas de limite | hachage adapté, MFA, rate limiting, messages non énumérants | test de force brute, énumération |
| Session mal gérée (CWE-384/613) | session non renouvelée, sans expiration | régénérer l'ID à la connexion, expiration, révocation, cookies `HttpOnly; Secure; SameSite` | inspection des cookies |
| Security misconfiguration | debug, CORS `*`, en-têtes absents, comptes par défaut | configuration durcie par environnement | scan de configuration, DAST |
| Insecure deserialization (CWE-502) | désérialisation de données non fiables (pickle, BinaryFormatter, Java natif) | formats de données simples (JSON) + validation de schéma | SAST |
| SSRF (CWE-918) | le serveur appelle une URL fournie | liste blanche de destinations, blocage IP internes/métadonnées cloud, pas de redirections suivies | test vers `169.254.169.254`, `localhost` |
| Path traversal (CWE-22) | chemin construit depuis une entrée | identifiants plutôt que noms, normaliser puis vérifier que le chemin reste sous la racine | test `../../etc/passwd` |
| Command injection (CWE-78) | shell avec entrée utilisateur | éviter le shell ; API avec liste d'arguments (`subprocess.run([...], shell=False)`) ; liste blanche | SAST, test `; rm` |
| Race conditions (CWE-362) | vérification puis action non atomique | transactions, verrous, contraintes uniques, opérations atomiques | tests concurrents |
| Exposition de données sensibles (CWE-200) | réponses trop riches, logs | DTO de sortie explicites, masquage dans les logs | revue des réponses API |
| Upload non sûr (CWE-434) | type/taille non contrôlés | liste blanche d'extensions **et** vérification du contenu, taille max, renommage, stockage hors racine web, antivirus si pertinent | upload de `.php`, fichier énorme |
| Open redirect (CWE-601) | redirection vers URL fournie | liste blanche ou chemins relatifs uniquement | test `?next=https://evil` |

Référentiels : **OWASP Top 10** (classement des risques web), **OWASP ASVS** (exigences vérifiables par niveau L1/L2/L3 — à utiliser comme liste d'exigences), **OWASP API Security Top 10**, **OWASP SAMM** (maturité du processus), **CWE** (faiblesses), **CVE** (vulnérabilités publiées), **CVSS** (score de sévérité). Vérifier l'édition en vigueur de chaque référentiel.

Correspondance ASVS ↔ maturité (indicative) : MVP → L1 ; Production avec données sensibles → L2 ; Critical → L3.

### E. Identité et contrôle d'accès

- **Authentification** : utiliser un fournisseur ou une bibliothèque éprouvés (Keycloak, Auth0, Entra ID, Cognito, Django auth, ASP.NET Identity, Spring Security). Ne pas écrire son propre protocole.
- **Mots de passe** : Argon2id (recommandé), scrypt ou bcrypt avec paramètres actuels ; longueur minimale ≥ 8 (≥ 12 recommandée pour l'admin), vérification contre mots de passe compromis, pas de règles de composition arbitraires ni de rotation forcée sans motif (NIST SP 800-63B).
- **MFA** : obligatoire pour les comptes à privilèges ; TOTP ou WebAuthn/passkeys de préférence au SMS.
- **OAuth 2.0 / OIDC** : flux Authorization Code + PKCE pour SPA et mobile ; jamais le flux implicite ; valider `iss`, `aud`, `exp`, signature, `nonce`.
- **SAML** : fédération d'entreprise ; valider les signatures avec une bibliothèque maintenue.
- **JWT** : algorithme fixé côté serveur (refuser `none`), durée courte, révocation via refresh tokens rotatifs ; ne pas y mettre de données sensibles (encodé, pas chiffré) ; pour une application web classique, une session serveur avec cookie est souvent plus simple et plus sûre.
- **Autorisation** : **RBAC** (rôles) pour la plupart des applications ; **ABAC** (attributs : propriétaire, tenant, département, horaire) quand les règles dépendent de la ressource. Centraliser la décision (politique unique, middleware/guards), vérifier à chaque requête côté serveur.
- **Fédération** : SSO via OIDC/SAML ; provisionnement/déprovisionnement (SCIM si besoin).

### F. Cryptographie

| Besoin | Choix recommandé | À proscrire |
|---|---|---|
| Transport | TLS 1.2 minimum, TLS 1.3 de préférence | SSL, TLS 1.0/1.1, certificats auto-signés en prod |
| Chiffrement symétrique | AES-256-GCM ou ChaCha20-Poly1305 (AEAD) via bibliothèque haut niveau (libsodium, `cryptography` Fernet/AESGCM, Tink) | ECB, CBC sans MAC, algorithmes maison |
| Asymétrique | RSA ≥ 3072, ECDSA/Ed25519, X25519 | RSA 1024 |
| Hachage d'intégrité | SHA-256/SHA-3 | MD5, SHA-1 pour la sécurité |
| Mots de passe | Argon2id, scrypt, bcrypt | SHA-256 seul, même salé |
| Aléa | CSPRNG (`secrets`, `crypto.randomBytes`, `SecureRandom`) | `random`, `Math.random` |
| Signatures | Ed25519, ECDSA P-256 | |

**Gestion des clés** : stocker dans un KMS/HSM ou un gestionnaire de secrets (Vault, Azure Key Vault, AWS KMS/Secrets Manager, GCP Secret Manager) ; séparer clés et données ; rotation planifiée ; journal d'accès. **Certificats** : renouvellement automatisé (ACME) et alerte d'expiration.

### G. Sécurité du cycle de développement (DevSecOps)

| Contrôle | Outil indicatif | Moment |
|---|---|---|
| Secret scanning | Gitleaks, TruffleHog, GitHub secret scanning | pre-commit + CI |
| SAST | Semgrep, CodeQL, SonarQube | CI à chaque PR |
| SCA (dépendances) | Dependabot, Renovate, OSV-Scanner, pip-audit, npm audit, Trivy | CI + veille continue |
| Container scanning | Trivy, Grype | build d'image |
| IaC scanning | Checkov, tfsec/Trivy config, KICS | CI |
| DAST | OWASP ZAP | environnement de test, avant release |
| SBOM | Syft, CycloneDX, SPDX | à chaque release |

**Security gates** : bloquer la fusion sur secret détecté et vulnérabilité critique exploitable ; les autres résultats sont triés (vrai/faux positif, exploitabilité, correctif disponible) et tracés dans un registre des vulnérabilités avec délai de correction selon la sévérité (ex. critique : 7 jours, haute : 30 jours — à adapter à la politique de l'organisation).

### H. Sécurité opérationnelle

- **Journaliser** les événements de sécurité : connexions réussies/échouées, changements de droits, accès aux données sensibles, actions admin, erreurs d'autorisation. Format structuré, horodatage UTC, identifiant de corrélation, **sans** secrets ni données sensibles en clair.
- **Surveiller et alerter** : pics d'échecs d'authentification, erreurs 403/500 anormales, créations de comptes admin.
- **Réponse aux incidents** : procédure (détection, qualification, confinement, éradication, restauration, retour d'expérience), contacts, obligations de notification (→ [08](08-compliance-and-privacy.md)).
- **Sauvegardes et PRA** : voir [04](04-database-engineering.md) et [11](11-performance-and-reliability.md) ; sauvegardes protégées contre le chiffrement par rançongiciel (copie hors ligne/immuable).

## Méthodes

Résumé des méthodes à sélectionner selon le contexte : STRIDE (défaut pour les applications), LINDDUN (données personnelles), Attack Trees (scénario critique), PASTA (projet critique orienté métier), EBIOS RM / ISO 27005 (analyse de risques organisationnelle), OWASP ASVS (exigences vérifiables), OWASP SAMM (maturité du processus).

## Procédures

### P1 — Sécurité dans un nouveau projet

1. Phase 1 : inventorier actifs et données (classification : public / interne / confidentiel / sensible).
2. Phase 3 : diagramme de flux avec frontières de confiance → STRIDE → contrôles → exigences de sécurité (niveau ASVS cible).
3. Phase 6 : secrets hors du code (`.env` ignoré par Git + `.env.example`), secret scanning, SAST et SCA en CI, en-têtes de sécurité.
4. Phase 7 : appliquer [secure-development.md](standards/secure-development.md) ; tests d'accès négatifs.
5. Phase 8 : revue avec la [checklist sécurité](checklists/security-review.md) ; mise à jour du modèle de menace ; registre des risques résiduels.
6. Phase 10-11 : configuration durcie, journalisation, veille des vulnérabilités.

### P2 — Revue de sécurité d'un existant

Suivre [workflows/security-review.md](workflows/security-review.md).

### P3 — Traiter une vulnérabilité découverte

1. Qualifier : composant, exploitabilité, impact, score CVSS si pertinent.
2. Confiner si exploitation possible (désactivation de fonctionnalité, règle WAF) — avec validation humaine si production.
3. Corriger la cause racine + test de non-régression qui démontre la faille corrigée.
4. Rechercher les occurrences similaires ailleurs dans le code.
5. Vérifier si des données ont été exposées (→ obligations de notification, [08](08-compliance-and-privacy.md)).
6. Documenter.

### En-têtes HTTP de sécurité (applications web)

`Strict-Transport-Security`, `Content-Security-Policy` (sans `unsafe-inline` si possible), `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, protection anti-clickjacking via `frame-ancestors` (CSP). CORS : liste explicite d'origines, jamais `*` avec credentials.

## Outils

Semgrep, CodeQL, SonarQube, Bandit (Python), Brakeman (Rails), gosec, Gitleaks, TruffleHog, Trivy, Grype, Syft, OSV-Scanner, Dependabot, Renovate, Checkov, OWASP ZAP, Burp Suite (tests manuels autorisés), OWASP Threat Dragon, Microsoft Threat Modeling Tool. Les tests d'intrusion ne s'effectuent que sur des systèmes pour lesquels une autorisation explicite existe.

## Livrables

- Modèle de menace (diagramme de flux + menaces + contrôles + risques résiduels).
- Analyse des risques et plan de traitement.
- Exigences de sécurité (référencées ASVS si pertinent).
- Registre des vulnérabilités (ID, source, sévérité, statut, échéance).
- Checklist de sécurité complétée avec statuts.
- Rapport d'audit et plan de remédiation (cf. [15](15-technical-audit.md)).

## Critères de qualité

- Chaque frontière de confiance a ses contrôles d'authentification, d'autorisation et de validation.
- Chaque menace STRIDE pertinente a un traitement ou une acceptation explicite.
- Aucun secret dans le dépôt (scan exécuté, pas supposé).
- Tests négatifs d'autorisation présents pour chaque rôle et ressource sensible.
- Dépendances scannées ; vulnérabilités critiques traitées ou justifiées.
- Les affirmations de sécurité indiquent leur preuve et leurs limites.

## Erreurs à éviter

- « C'est sécurisé » sans évaluation ; « HTTPS donc sécurisé ».
- Contrôle d'accès uniquement dans le frontend (masquer un bouton n'est pas une autorisation).
- Cryptographie maison, ou chiffrement sans authentification (AEAD).
- Messages d'erreur révélant si un email existe (énumération de comptes).
- Logs contenant mots de passe, tokens, numéros de carte ou données de santé.
- JWT stocké en `localStorage` sans analyse du risque XSS ; JWT sans expiration.
- Désactiver la vérification TLS (`verify=False`) pour « faire marcher ».
- Considérer un scan automatique sans résultat comme une preuve d'absence de faille.
- Tester des attaques sur un système sans autorisation.

## Références utiles

- OWASP : Top 10, ASVS, API Security Top 10, SAMM, Cheat Sheet Series, WSTG, Top 10 for LLM Applications.
- MITRE CWE / CVE ; FIRST CVSS ; NIST SP 800-63B (identité numérique), NIST SP 800-218 (SSDF).
- ANSSI : guide EBIOS Risk Manager, recommandations de sécurité (TLS, journalisation, développement sécurisé).
- CIS Benchmarks et CIS Controls.
- Liés : [08](08-compliance-and-privacy.md), [12](12-ai-engineering.md), [15](15-technical-audit.md), [checklists/security-review.md](checklists/security-review.md).
