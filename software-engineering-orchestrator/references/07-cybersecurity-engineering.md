# 07 — Cybersécurité

## Objectif

Contrôles proportionnés, dès la conception. Trouver et prouver des failles : [application-security](standards/application-security.md). Coder : [secure-development](standards/secure-development.md). Revue : [security-review](workflows/security-review.md).

Module obligatoire si : authentification, données sensibles ou personnelles, API exposée, upload, paiement, multi-tenant, LLM, exécution de commandes.

## Modèle de menace

1. Diagramme de flux avec **frontières de confiance** ; actifs classés (public, interne, confidentiel, sensible).
2. **STRIDE** sur les éléments qui traversent une frontière. Ne garder que les menaces plausibles : menace, scénario, contrôle, test, risque résiduel et qui l'accepte.
3. Compléter : vie privée (LINDDUN) si données personnelles ; risques LLM ([12](12-ai-engineering.md)) ; attaquant interne et administrateur.
4. Le mettre à jour quand un flux ou une frontière change.

Proportion : 10 à 15 menaces pour un MVP ; méthode formelle (EBIOS RM, ISO 27005) et validation RSSI en Enterprise. Cible OWASP ASVS indicative : MVP L1, Production sensible L2, Critical L3. [Template](../assets/templates/threat-model-template.md) · [exemple](examples/threat-model-example.md).

## Décisions par défaut

- **Identité** : fournisseur ou bibliothèque éprouvés, OIDC si l'entreprise a un annuaire ; jamais de protocole maison. Authorization Code + PKCE.
- **Session web** : session serveur en cookie `HttpOnly; Secure; SameSite` avant JWT. JWT : durée courte, algorithme fixé, `iss`/`aud`/`exp` vérifiés, révocation prévue.
- **Mots de passe** : Argon2id (sinon scrypt, bcrypt) ; longueur plutôt que règles de composition ; contrôle des mots de passe compromis ; pas de rotation forcée. MFA pour les comptes à privilèges, passkey ou TOTP avant SMS.
- **Autorisation** : refus par défaut, décision centralisée côté serveur, **par objet** (propriétaire, tenant). Un identifiant non devinable ne remplace pas ce contrôle.
- **Cryptographie** : bibliothèque de haut niveau, chiffrement authentifié (AES-GCM, ChaCha20-Poly1305), TLS 1.2+, aléa cryptographique, clés dans un KMS ou gestionnaire de secrets avec rotation.
- **CI** : scan de secrets, SAST, dépendances, images. Bloquer sur secret ou critique exploitable ; délais de correction indicatifs : critique 7 jours, haute 30.
- **Journal de sécurité** : connexions, refus, droits modifiés, actions admin ; sans secret ni donnée sensible ; alerte sur les anomalies.
- **Sauvegardes** avec copie hors ligne ou immuable.

## Traiter une vulnérabilité

Qualifier l'exploitabilité et l'exposition → confiner (accord si production) → corriger la cause avec un test → chercher les variantes → révoquer ce qui a pu fuiter → évaluer la notification ([08](08-compliance-and-privacy.md)) → documenter.

Secret reçu dans la conversation ou trouvé dans le code : ne pas le répéter, le sortir du code (variable d'environnement, `.env.example` factice), recommander sa rotation.

## Erreurs à éviter

Contrôle d'accès seulement dans l'interface ; « HTTPS donc sécurisé » ; scan vide pris pour une preuve ; `verify=False` ; énumération de comptes par les messages d'erreur ; test offensif sans autorisation écrite.

## Livrables

Modèle de menace, exigences de sécurité, matrice d'accès, registre des vulnérabilités, risques résiduels acceptés, [checklist](checklists/security-review.md).
