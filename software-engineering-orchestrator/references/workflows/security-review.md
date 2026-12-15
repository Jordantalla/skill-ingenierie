# Workflow — Revue de sécurité

> Identifier les risques de sécurité d'un projet (conception ou code) et produire des constats prouvés, priorisés et actionnables. Ce workflow **n'est pas un test d'intrusion** : aucune attaque active sur un système sans autorisation explicite et périmètre écrit.

## Déclencheurs

« Analyse les risques de sécurité », « mon appli est-elle sécurisée ? », « revue de sécurité », « vulnérabilités », avant une mise en production.

## Étape 1 — Cadrer

- Périmètre : code, configuration, infrastructure, conception seule ?
- Contexte : type d'application, exposition (Internet, interne), données traitées, utilisateurs et rôles, maturité.
- Accès disponibles et interdits (pas de production, pas d'outil externe sans accord).
- Référentiel cible : OWASP ASVS niveau L1/L2/L3, exigences client, politique interne.

## Étape 2 — Modéliser

1. Diagramme de flux de données : acteurs, processus, stockages, flux, **frontières de confiance**.
2. Inventaire des actifs (données sensibles, secrets, fonctions critiques) et des points d'entrée (routes, formulaires, uploads, API, files, tâches planifiées, webhooks, CLI).
3. STRIDE par élément (+ LINDDUN si données personnelles, + OWASP LLM si IA).
Référence : [07](../07-cybersecurity-engineering.md) §C, [threat-model-template](../../assets/templates/threat-model-template.md).

## Étape 3 — Examiner [Claude Code]

Ordre d'efficacité :
1. **Secrets** : scan de l'historique Git (Gitleaks/TruffleHog si disponibles ; sinon recherche de motifs : `password`, `secret`, `api_key`, `token`, `BEGIN PRIVATE KEY`, chaînes de connexion), fichiers `.env` commités, configuration.
2. **Dépendances** : audit des vulnérabilités connues (`npm audit`, `pip-audit`, `osv-scanner`, `dotnet list package --vulnerable`, Trivy) — exécuter localement ce qui est disponible, sans envoyer le code à un service tiers sans accord.
3. **Authentification et sessions** : mécanisme, hachage, limitation des tentatives, cookies, récupération de compte, MFA admin.
4. **Autorisation** : pour chaque route/commande, qui peut l'appeler ? contrôle de propriété/tenant ? chercher les routes sans garde, les identifiants pris dans la requête.
5. **Entrées/injections** : requêtes SQL brutes, appels shell, chemins de fichiers, désérialisation, rendu HTML brut, URL sortantes, uploads.
6. **Configuration** : debug, CORS, en-têtes de sécurité, TLS, comptes par défaut, permissions de fichiers, Dockerfile (root), IaC (ports ouverts, stockage public, IAM large).
7. **Données** : chiffrement, logs (données sensibles ?), messages d'erreur, réponses API trop riches.
8. **Opérations** : journalisation des événements de sécurité, sauvegardes, procédure d'incident.
9. **SAST** (Semgrep, CodeQL, Bandit…) si disponible ; trier les résultats (pas de copier-coller brut).

Utiliser la [checklist de sécurité](../checklists/security-review.md) pour ne rien omettre.

## Étape 4 — Qualifier chaque constat

ID · titre · catégorie (CWE / OWASP) · localisation (fichier:ligne) · preuve (extrait, commande et sortie) · scénario d'exploitation · impact · sévérité (Critique/Haute/Moyenne/Basse) · confiance (Confirmé/Probable/Possible) · recommandation concrète (avec exemple de code corrigé si utile) · effort.

Ne pas gonfler : un constat théorique sans chemin d'exploitation plausible est classé bas ou en information.

## Étape 5 — Restituer

- Synthèse : niveau de risque global, 3 à 5 priorités, points positifs.
- Tableau des constats triés par sévérité.
- Plan de remédiation (immédiat / court terme / moyen terme).
- **Limites** : ce qui n'a pas été examiné ou exécuté.
- Formulation : « aucune vulnérabilité critique n'a été identifiée dans le périmètre examiné », jamais « l'application est sécurisée ».

Template : [audit-report-template](../../assets/templates/audit-report-template.md). Si données personnelles : compléter par l'analyse [08](../08-compliance-and-privacy.md).

## Étape 6 — Corriger (si demandé)

Une correction par constat, avec test démontrant la correction, puis revérification. Secrets exposés : **rotation** nécessaire (à faire par l'utilisateur ou avec son accord explicite), le retrait du dépôt ne suffit pas.
