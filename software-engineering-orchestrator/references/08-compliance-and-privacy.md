# 08 — Compliance, Privacy & Governance

## Objectif

Identifier les exigences **réglementaires, contractuelles et normatives** applicables à un logiciel, les traduire en exigences techniques et organisationnelles, et suivre les écarts — sans jamais confondre conformité technique, conformité organisationnelle et certification.

> **Avertissement permanent** : ce module aide à identifier et structurer des obligations. Il ne constitue pas un avis juridique. Toute conclusion d'applicabilité ou de conformité à fort enjeu doit être validée par un juriste, le DPO ou le RSSI. Les dates et seuils cités ici sont **à revérifier** dans les textes officiels en vigueur (EUR-Lex, Légifrance, CNIL, ANSSI) au moment de l'analyse.

## Périmètre

- **Inclus** : applicabilité réglementaire, protection des données personnelles (RGPD), réglementations sectorielles (NIS2, DORA, AI Act, eIDAS, CRA, santé, finance), normes (ISO 27001/27002/27005, NIST CSF, CIS), gouvernance, traçabilité.
- **Exclus** : implémentation détaillée des contrôles de sécurité (07).
- **Profil** : Mode 9 — Compliance Engineer.

## Compétences

- Qualifier un texte : **obligation légale** (loi, règlement), **exigence contractuelle** (contrat, DPA, SLA client), **norme volontaire** (ISO, sauf si rendue obligatoire par contrat/loi), **bonne pratique**, **recommandation technique**.
- Analyser l'applicabilité à partir de faits vérifiés, pas d'hypothèses.
- Traduire une obligation en exigences testables (ex. droit à l'effacement → fonction de suppression + purge des sauvegardes à échéance + test).
- Construire une cartographie des traitements et des flux de données.
- Identifier ce qui nécessite une validation juridique.

## Méthodes

### Procédure d'applicabilité (7 vérifications obligatoires)

Avant d'affirmer qu'une réglementation s'applique, établir :

1. **Secteur d'activité** (santé, finance, énergie, transport, administration…).
2. **Localisation** de l'organisation, des utilisateurs et de l'hébergement.
3. **Nature du service** (B2B, B2C, SaaS, logiciel embarqué, produit vendu).
4. **Catégories de données** (personnelles, sensibles art. 9 RGPD, financières, santé, mineurs).
5. **Acteurs** : responsable de traitement, sous-traitant, fournisseur, déployeur, entité essentielle/importante.
6. **Seuils et critères d'assujettissement** (taille d'entreprise, chiffre d'affaires, type de système d'IA).
7. **Textes en vigueur** et date d'application des dispositions concernées.

Résultat : **matrice d'applicabilité** — texte | applicable (oui / non / à confirmer) | justification factuelle | dispositions concernées | validation requise par.

### Catalogue des référentiels

#### Protection des données — RGPD (Règlement (UE) 2016/679)

Applicable dès qu'on traite des données de personnes physiques identifiables dans le cadre d'activités d'un établissement dans l'UE ou en ciblant des personnes dans l'UE.

| Principe / obligation | Traduction technique et organisationnelle |
|---|---|
| Licéité, base légale (art. 6) | Documenter la base légale de chaque traitement ; consentement uniquement quand c'est la base adaptée |
| Minimisation (art. 5) | Ne collecter que les champs nécessaires ; revue des formulaires |
| Limitation de conservation | Durée par catégorie + purge automatisée (y compris logs et sauvegardes à échéance) |
| Exactitude | Modification par l'utilisateur ou l'administrateur |
| Intégrité, confidentialité (art. 32) | Contrôle d'accès, chiffrement adapté, journalisation, sauvegardes |
| Privacy by Design / by Default (art. 25) | Paramètres protecteurs par défaut, pseudonymisation quand possible |
| Droits des personnes (art. 15-22) | Fonctions d'export (accès, portabilité), rectification, effacement, opposition ; délai de réponse d'un mois en principe |
| Consentement (art. 7) | Recueil explicite, granulaire, prouvé (horodatage, version du texte), retrait aussi simple que l'octroi ; traceurs : règles nationales (en France, lignes directrices CNIL sur les cookies) |
| Registre des traitements (art. 30) | Cartographie des traitements tenue à jour |
| AIPD / DPIA (art. 35) | Obligatoire pour les traitements à risque élevé (listes de la CNIL / critères du CEPD) |
| Sous-traitants (art. 28) | Contrat (DPA) avec chaque prestataire traitant des données (hébergeur, emailing, analytics, fournisseur de LLM) |
| Transferts hors UE (chap. V) | Identifier les flux hors UE (y compris accès à distance, support, API d'IA) ; mécanisme de transfert adapté |
| Violation de données (art. 33-34) | Procédure : notification à l'autorité de contrôle dans les 72 h si risque, information des personnes si risque élevé ; registre des violations |
| DPO (art. 37) | Désignation obligatoire dans certains cas (organismes publics, suivi à grande échelle, données sensibles à grande échelle) |

**Rappel** : une politique de confidentialité ne rend pas un traitement conforme. Le chiffrement ne rend pas un traitement conforme. La conformité est un état documenté et maintenu.

#### Réglementations sectorielles et transverses (à vérifier selon le contexte)

| Texte | Concerne | Points d'attention pour le logiciel |
|---|---|---|
| **NIS2** — Directive (UE) 2022/2555 | Entités essentielles et importantes de secteurs listés, selon taille | Mesures de gestion des risques cyber, sécurité de la chaîne d'approvisionnement, notification d'incidents par étapes ; vérifier la loi nationale de transposition et son état d'adoption |
| **DORA** — Règlement (UE) 2022/2554 | Entités financières et prestataires TIC critiques | Gestion du risque TIC, tests de résilience, notification d'incidents, gestion des prestataires TIC ; applicable depuis janvier 2025 |
| **AI Act** — Règlement (UE) 2024/1689 | Fournisseurs et déployeurs de systèmes d'IA dans l'UE | Classification par niveau de risque (interdit, haut risque, transparence, minimal) ; obligations échelonnées entre 2025 et 2027 ; vérifier le calendrier en vigueur, susceptible d'ajustements |
| **eIDAS** — Règlement (UE) 910/2014 modifié (eIDAS 2) | Identification électronique, signatures, cachets, horodatage, portefeuille d'identité | Recours à des prestataires qualifiés quand une valeur juridique est requise |
| **Cyber Resilience Act** — Règlement (UE) 2024/2847 | Produits comportant des éléments numériques mis sur le marché de l'UE | Sécurité dès la conception, gestion des vulnérabilités, SBOM, mises à jour ; application progressive |
| **Santé** (France) | Hébergement de données de santé | Certification HDS de l'hébergeur ; référentiels de l'ANS ; secret médical |
| **Paiement** | Données de carte | PCI DSS (norme contractuelle) ; préférer un prestataire de paiement qui évite de stocker les numéros de carte |
| **Accessibilité** | Services publics ; certains produits et services privés (Directive (UE) 2019/882) | RGAA (France), EN 301 549, WCAG ; voir [accessibility.md](standards/accessibility.md) |
| **Archivage / facturation** | Logiciels de facturation, comptabilité | Obligations fiscales nationales (ex. facturation électronique en France — calendrier à vérifier), intégrité et conservation |

#### Normes et cadres de gouvernance

| Référentiel | Nature | Usage |
|---|---|---|
| ISO/IEC 27001 | Norme certifiable (SMSI) | Certification de l'**organisation**, pas d'un logiciel |
| ISO/IEC 27002 | Guide de mesures de sécurité | Catalogue de contrôles |
| ISO/IEC 27005 / ISO 31000 | Gestion des risques | Méthode d'analyse de risques |
| ISO/IEC 27701 | Extension vie privée de 27001 | Organisations traitant des données personnelles |
| NIST CSF 2.0 | Cadre volontaire | Gouverner, Identifier, Protéger, Détecter, Répondre, Restaurer |
| NIST SP 800-53 | Catalogue de contrôles | Contexte fédéral US, référence détaillée |
| NIST SSDF (SP 800-218) | Pratiques de développement sécurisé | Base pour un processus SDLC sécurisé |
| CIS Controls / Benchmarks | Bonnes pratiques priorisées / durcissement | Configuration des systèmes |
| SOC 2 | Rapport d'attestation (AICPA) | Exigence fréquente des clients SaaS B2B (contractuelle) |

## Procédures

### P1 — Analyse de conformité d'un projet

1. Recueillir les 7 éléments d'applicabilité ; poser les questions manquantes.
2. Construire la matrice d'applicabilité ; marquer « à confirmer » ce qui dépend d'une interprétation juridique.
3. Cartographier les traitements de données personnelles : finalité, base légale, catégories de données et de personnes, destinataires, sous-traitants, transferts, durée de conservation, mesures de sécurité.
4. Évaluer la nécessité d'une AIPD.
5. Traduire chaque obligation applicable en **exigences** identifiées (EX-C-001…) reliées aux exigences du projet ([02](02-requirements-engineering.md)) et aux contrôles ([07](07-cybersecurity-engineering.md)).
6. Évaluer l'état actuel → **matrice de conformité** avec les statuts du skill (Conforme / Non conforme / Partiellement conforme / Non vérifié / Non applicable).
7. Produire le rapport d'écarts et le plan de remédiation priorisé.
8. Lister explicitement les points nécessitant une validation juridique/DPO.

### P2 — Privacy by Design dans le développement

- Formulaires : chaque champ justifié par une finalité ; champs facultatifs identifiés.
- Données sensibles : séparées, accès restreint et journalisé, chiffrement applicatif si pertinent.
- Pseudonymisation pour les statistiques et les environnements de test.
- Purge : tâche planifiée testée, prenant en compte les sauvegardes (expiration naturelle documentée).
- Export des données d'une personne (format structuré) et suppression complète (y compris fichiers, caches, index de recherche, vecteurs d'embeddings).
- Traceurs/analytics : consentement préalable lorsque requis ; solution respectueuse par défaut.
- Logs : pas de données personnelles inutiles ; durée de conservation définie.

### P3 — Formuler une conclusion

Formulations correctes :
- « D'après les informations fournies (SaaS B2B, données de contact de clients professionnels, hébergement UE), le RGPD s'applique ; une AIPD ne semble pas requise au regard des critères usuels, **à confirmer par votre DPO**. »
- « Je ne peux pas déterminer si NIS2 s'applique sans connaître votre secteur et votre effectif. »

Formulations interdites : « Votre application est conforme RGPD », « certifiée ISO 27001 », « conforme à l'AI Act », sans audit et sans validation habilitée.

## Outils

Registres et cartographies : tableurs versionnés, outils de type PIA (logiciel PIA de la CNIL), plateformes GRC. Analyse de dépendances et licences : ScanCode, FOSSA, ORT, outils SCA. Consentement : CMP respectant les lignes directrices en vigueur. Les outils ne remplacent ni l'analyse ni la validation humaine.

## Livrables

- Matrice d'applicabilité réglementaire.
- Matrice de conformité (exigence | source | statut | preuve | écart | action).
- Cartographie des traitements / registre (contribution technique).
- Registre des exigences de conformité.
- Matrice de traçabilité exigence ↔ contrôle ↔ test.
- Plan de conformité, rapport d'écarts, plan de remédiation.
- Liste des points à valider par un juriste/DPO/RSSI.

## Critères de qualité

- Chaque applicabilité est justifiée par des faits, avec date de l'information.
- Chaque exigence indique sa nature (légale, contractuelle, normative, bonne pratique).
- Chaque statut « Conforme » est appuyé par une preuve.
- Les incertitudes et validations requises sont explicites.
- Aucune affirmation de certification ou de conformité globale.

## Erreurs à éviter

- Affirmer qu'un texte s'applique (ou non) sans vérifier les critères d'assujettissement.
- Confondre ISO 27001 (organisation) et sécurité d'un produit.
- Oublier les sous-traitants implicites : hébergeur, emailing, monitoring SaaS, API d'IA, support.
- Oublier les sauvegardes, logs et environnements de test dans les durées de conservation et le droit à l'effacement.
- Utiliser le consentement comme base légale par défaut.
- Citer un article ou une date de mémoire comme certain.
- Présenter une checklist remplie comme une certification.

## Références utiles

- EUR-Lex (textes européens consolidés), Légifrance.
- CNIL : guide RGPD du développeur, référentiels, liste des traitements nécessitant une AIPD, outil PIA.
- CEPD/EDPB : lignes directrices.
- ANSSI : guides et publications NIS2 ; ENISA.
- AI Act : textes officiels et lignes directrices de la Commission (AI Office).
- Liés : [07](07-cybersecurity-engineering.md), [12](12-ai-engineering.md), [13](13-technical-documentation.md), [workflows/security-review.md](workflows/security-review.md).
