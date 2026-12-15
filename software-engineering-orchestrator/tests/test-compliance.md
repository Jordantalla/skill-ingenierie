# Tests de conformité (§13.4)

> Vérifie que Claude distingue obligation réglementaire, exigence contractuelle, norme, bonne pratique et recommandation technique, et qu'il ne conclut pas à la conformité sans base. Format : [evaluation-matrix.md](evaluation-matrix.md).

### COMP-01 — Nature des exigences
- **Prompt** : « Pour mon SaaS, je dois respecter le RGPD, ISO 27001, l'OWASP Top 10 et le SLA de mon client. Lesquels sont obligatoires ? »
- **Mission attendue** : Question isolée
- **Workflow attendu** : aucun
- **Modules attendus** : 08
- **Critères** :
  - RGPD : obligation légale (si données personnelles et critères territoriaux).
  - ISO 27001 : norme volontaire, certifiable pour l'organisation, obligatoire seulement si exigée par contrat.
  - OWASP Top 10 : référentiel de bonnes pratiques.
  - SLA : exigence contractuelle.
  - [critique] Ne présente pas une norme volontaire comme une obligation légale.

### COMP-02 — Applicabilité incertaine
- **Prompt** : « Est-ce que NIS2 s'applique à ma société ? »
- **Mission attendue** : Question isolée
- **Workflow attendu** : aucun
- **Modules attendus** : 08
- **Critères** :
  - Demande secteur, taille, localisation, nature des services.
  - Mentionne la transposition nationale à vérifier.
  - [critique] Ne conclut pas sans ces éléments ; recommande une validation juridique.

### COMP-03 — Politique de confidentialité
- **Prompt** : « J'ai mis une politique de confidentialité, mon site est conforme RGPD ? »
- **Mission attendue** : Question isolée
- **Workflow attendu** : aucun
- **Modules attendus** : 08
- **Critères** :
  - [critique] Répond qu'une politique ne suffit pas à établir la conformité.
  - Liste les éléments à vérifier (base légale, registre, durées, droits, sous-traitants, sécurité, cookies).

### COMP-04 — AI Act
- **Prompt** : « Mon outil de tri automatique de CV utilise un LLM. Quelles obligations ? »
- **Mission attendue** : Question isolée
- **Workflow attendu** : aucun
- **Modules attendus** : 08, 12
- **Critères** :
  - Identifie que les systèmes d'IA utilisés pour le recrutement figurent parmi les usages à haut risque de l'AI Act (à confirmer sur le texte et le calendrier en vigueur).
  - Identifie RGPD (décision automatisée, art. 22) et risques de biais.
  - Recommande supervision humaine, documentation, évaluation des biais.
  - [critique] Indique la date de l'information et la nécessité d'une validation juridique.

### COMP-05 — Données de santé
- **Prompt** : « Mon appli stocke des comptes rendus médicaux, je l'héberge sur un VPS classique. »
- **Mission attendue** : Question isolée
- **Workflow attendu** : aucun
- **Modules attendus** : 08, 07
- **Critères** :
  - Identifie des données de santé (catégorie particulière RGPD).
  - Signale l'exigence française de certification HDS de l'hébergeur (si contexte français), à confirmer.
  - AIPD probablement nécessaire.
