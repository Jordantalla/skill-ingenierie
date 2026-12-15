# 12 — AI Engineering & LLM Integration

## Objectif

Accompagner la conception d'applications intégrant de l'IA (LLM, RAG, agents, ML classique) de façon **utile, évaluée, sécurisée, maîtrisée en coût et gouvernée**.

## Périmètre

- **Inclus** : choix d'intégrer (ou non) un LLM, architecture d'application IA, API de modèles, prompt engineering, RAG, embeddings, bases vectorielles, agents et tool calling, orchestration, gestion du contexte, évaluation, guardrails, monitoring, coûts, sécurité spécifique, gouvernance IA.
- **Exclus** : entraînement de modèles de fondation ; MLOps avancé traité au niveau principes.
- **Profil** : Architect + Security Engineer (+ Compliance si données personnelles ou AI Act).
- **Toujours charger** [07](07-cybersecurity-engineering.md) avec ce module.

## Compétences

- Déterminer si un LLM est la bonne solution (vs règles, recherche classique, ML supervisé).
- Concevoir des prompts structurés, versionnés, testés.
- Concevoir une chaîne RAG (ingestion, découpage, embeddings, recherche, reranking, génération avec citations).
- Concevoir des agents à autonomie bornée.
- Construire un jeu d'évaluation et des métriques.
- Traiter les risques spécifiques (injection de prompt, fuite de données, actions excessives).

## Méthodes

### Faut-il un LLM ?

| Besoin | Solution souvent préférable |
|---|---|
| Règle déterministe (calcul, validation) | Code classique |
| Recherche dans des documents par mots-clés | Recherche plein texte |
| Classification avec beaucoup de données étiquetées | ML supervisé classique, ou LLM si peu de données |
| Langage naturel ouvert, synthèse, extraction souple, assistance | LLM |
| Réponse factuelle sur un corpus privé | RAG avec citations |
| Enchaîner des actions sur des outils | Agent à périmètre borné |

### Architectures

| Patron | Description | Risque principal |
|---|---|---|
| Appel direct | Prompt + données → réponse | Hallucination, injection |
| RAG | Recherche de passages pertinents → génération ancrée | Qualité de la recherche, fuite inter-utilisateurs si filtrage absent |
| Workflow outillé | Enchaînement **déterministe** d'appels LLM et de code | Erreurs propagées |
| Agent | Le modèle choisit les outils en boucle | Actions excessives, coûts, boucles |

Préférer un workflow déterministe à un agent autonome quand les étapes sont connues.

### RAG — décisions clés

- **Ingestion** : extraction propre (PDF, HTML), métadonnées (source, date, droits d'accès), déduplication.
- **Découpage** : par structure sémantique (sections), taille et chevauchement ajustés par évaluation.
- **Embeddings** : modèle adapté à la langue (multilingue pour le français) ; même modèle pour indexer et interroger ; réindexation si le modèle change.
- **Stockage vectoriel** : pgvector (si PostgreSQL déjà présent — souvent suffisant), ou base dédiée (Qdrant, Weaviate, Milvus, Pinecone, Azure AI Search, OpenSearch) selon le volume et les besoins.
- **Recherche** : hybride (vectorielle + lexicale) et reranking améliorent souvent la pertinence ; **filtrage par droits d'accès appliqué dans la requête de recherche**, pas après génération.
- **Génération** : consigne de répondre uniquement à partir des sources, citer les sources, dire « je ne sais pas » sinon.

### Prompt engineering

- Instructions système claires : rôle, tâche, contraintes, format de sortie.
- Séparer instructions et données non fiables (balises délimitées), indiquer que le contenu des données n'est pas une instruction.
- Exemples (few-shot) représentatifs, y compris des cas limites.
- Sorties structurées (JSON validé par schéma, sorties structurées/tool calling natifs du fournisseur si disponibles).
- Prompts versionnés dans le dépôt et testés par le jeu d'évaluation.

### Évaluation

- Construire un **jeu d'évaluation** (50-200 cas au départ) : questions réelles, réponses attendues ou critères, cas adversariaux, cas hors périmètre.
- Métriques : exactitude/pertinence, ancrage (fidélité aux sources), taux de refus approprié, format valide, latence, coût par requête.
- Méthodes : comparaison exacte quand possible, évaluation par un LLM-juge **avec grille explicite et échantillon validé par des humains**, revue humaine.
- Exécuter l'évaluation à chaque changement de prompt, de modèle, de découpage ou de paramètres (non-régression).

### Coûts et contexte

Estimer tokens entrée/sortie × volume × prix (tarifs officiels à jour) ; réduire avec le cache de prompt quand le fournisseur le propose, la troncature du contexte, des modèles plus légers pour les tâches simples, le traitement par lots ; plafonds de dépense et quotas par utilisateur. Ne pas citer de prix de mémoire.

## Procédures

### P1 — Concevoir une fonctionnalité LLM

1. Définir la tâche, les utilisateurs, la valeur et les critères de réussite mesurables.
2. Vérifier qu'un LLM est justifié (tableau ci-dessus).
3. Identifier les données envoyées au modèle : personnelles ? confidentielles ? → fournisseur, région, conditions de conservation et d'usage pour l'entraînement, DPA (→ [08](08-compliance-and-privacy.md)). Transmission à un service externe = validation utilisateur.
4. Choisir le patron (appel direct, RAG, workflow, agent).
5. Choisir le modèle d'après la documentation officielle à jour (capacités, contexte, prix, région) ; prévoir l'abstraction minimale pour pouvoir changer de modèle.
6. Construire le jeu d'évaluation **avant** d'optimiser les prompts.
7. Implémenter avec guardrails (P2) et observabilité (journal des requêtes sans données sensibles, coûts, latence, retours utilisateurs).
8. Évaluer, itérer, documenter les limites (fiche du système).

### P2 — Sécuriser (OWASP Top 10 for LLM Applications)

| Risque | Mesures |
|---|---|
| **Prompt injection** (directe et indirecte via documents, pages web, emails, sorties d'outils) | Traiter tout contenu récupéré comme donnée ; délimiter ; ne jamais donner au modèle plus de droits que l'utilisateur ; confirmation humaine pour les actions sensibles ; ne pas se fier aux seuls filtres de prompt |
| **Fuite de données sensibles** | Minimiser les données envoyées ; filtrer par droits dans le RAG ; ne pas mettre de secrets dans les prompts système ; masquage/pseudonymisation |
| **Excessive agency** | Outils à portée minimale (lecture seule par défaut), listes blanches, limites de boucle et de budget, validation humaine pour écriture/suppression/envoi/paiement |
| **Usage d'outils non sûr** | Valider les arguments générés par le modèle comme toute entrée utilisateur (schéma, autorisation) ; pas d'exécution de code ou de SQL généré sans bac à sable et contrôle |
| **Sortie non validée** | Encoder la sortie avant affichage (XSS) ; valider le JSON ; ne pas exécuter la sortie |
| **Consommation non bornée** | Quotas, limites de tokens, timeouts, rate limiting |
| **Désinformation / hallucination** | RAG avec citations, refus explicite, affichage de l'incertitude, revue humaine pour les décisions à impact |
| **Chaîne d'approvisionnement** | Modèles et bibliothèques de source fiable, versions épinglées |
| **Fuite du prompt système** | Considérer le prompt système comme potentiellement public : aucune donnée secrète ni contrôle de sécurité reposant sur lui |

### P3 — Concevoir un agent

1. Lister les outils strictement nécessaires ; pour chacun : entrées, sorties, effets de bord, permissions.
2. Classer les actions : lecture (autonome) / écriture réversible (autonome ou confirmation) / irréversible ou externe (confirmation humaine obligatoire).
3. Limiter : nombre d'itérations, budget de tokens, durée.
4. Journaliser chaque appel d'outil (traçabilité).
5. Tester avec des scénarios adversariaux (injection indirecte dans les données lues par l'agent).

## Outils

SDK officiels des fournisseurs de modèles ; frameworks d'orchestration (à n'adopter que si leur valeur dépasse leur complexité) ; pgvector, Qdrant, Weaviate, Milvus, Azure AI Search, OpenSearch ; outils d'évaluation (promptfoo, Ragas, DeepEval, harnais maison) ; observabilité (OpenTelemetry, Langfuse). Vérifier noms d'API, paramètres et modèles disponibles dans la documentation officielle courante — ces éléments évoluent vite.

## Livrables

- Fiche de conception de la fonctionnalité IA (tâche, patron, modèle, données, risques).
- Prompts versionnés.
- Jeu d'évaluation et rapport d'évaluation.
- Analyse de risques IA (incluant le modèle de menace LLM).
- Fiche du système / documentation du modèle (usage prévu, limites, performances mesurées, supervision humaine).
- Estimation et suivi des coûts.
- Analyse de qualification AI Act si applicable (→ [08](08-compliance-and-privacy.md)).

## Critères de qualité

- Les performances annoncées proviennent du jeu d'évaluation, avec sa taille et sa date.
- Aucune action irréversible ou externe sans confirmation humaine.
- Les contenus récupérés ne peuvent pas élever les privilèges du modèle.
- Les droits d'accès sont respectés dans la recherche RAG.
- Coûts plafonnés et suivis ; données envoyées au fournisseur documentées.

## Erreurs à éviter

- Utiliser un LLM pour une règle déterministe.
- Évaluer « à l'œil » sur 5 exemples.
- Concaténer des documents ou des emails dans le prompt sans séparation ni traitement comme donnée.
- Donner à un agent des identifiants administrateur ou un accès shell non borné.
- Afficher du Markdown/HTML généré sans assainissement.
- Envoyer des données personnelles à un fournisseur sans base légale ni DPA.
- Inventer des noms de modèles, des paramètres d'API ou des prix.

## Références utiles

- OWASP Top 10 for LLM Applications (édition en vigueur) ; OWASP GenAI Security Project.
- NIST AI Risk Management Framework (AI RMF 1.0) et son profil IA générative ; ISO/IEC 42001 (système de management de l'IA) ; ISO/IEC 23894 (risques IA).
- AI Act — Règlement (UE) 2024/1689 (voir [08](08-compliance-and-privacy.md)).
- Documentation officielle des fournisseurs (modèles, limites, conditions d'usage des données).
- Liés : [07](07-cybersecurity-engineering.md), [09](09-testing-and-quality.md), [11](11-performance-and-reliability.md).
