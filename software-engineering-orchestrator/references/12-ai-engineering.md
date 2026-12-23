# 12 — IA et LLM

## Objectif

Des fonctions d'IA utiles, **évaluées**, bornées en droits et en coût. Charger aussi [07](07-cybersecurity-engineering.md) ; [08](08-compliance-and-privacy.md) si données personnelles.

## Règles

- **Un LLM est-il justifié ?** Règle déterministe → code ; mots-clés → recherche plein texte ; classification avec données étiquetées → ML classique ; langage ouvert, synthèse, extraction souple → LLM.
- **Du plus simple au plus autonome** : appel direct → RAG → workflow déterministe → agent. Un agent seulement si les étapes ne sont pas connues d'avance.
- **Données envoyées au fournisseur** : lesquelles, région, conservation, usage pour l'entraînement, DPA. **Accord explicite avant tout envoi externe.**
- **Modèle, API et prix** : documentation officielle du jour, jamais de mémoire.
- **Jeu d'évaluation avant d'optimiser** : 50 cas ou plus, dont hors périmètre et adversariaux ; exactitude, fidélité aux sources, refus, latence, coût. Rejouer à chaque changement de prompt, de modèle ou de découpage. LLM-juge : grille explicite et échantillon validé par un humain.

## RAG

- **Droits d'accès appliqués dans la requête de recherche**, pas après la génération.
- pgvector suffit souvent si PostgreSQL est présent. Recherche hybride et reranking avant de changer de modèle.
- Réponse ancrée, sources citées, « je ne sais pas » accepté.

## Sécurité

- **Injection de prompt**, directe ou par document, page ou email : tout contenu récupéré est une donnée ; le modèle n'a jamais plus de droits que l'utilisateur ; un filtre de prompt n'est pas un contrôle d'accès.
- **Agent** : outils minimaux, lecture seule par défaut ; arguments validés comme une entrée utilisateur ; limites d'itérations, de budget et de durée ; **confirmation humaine** pour l'irréversible ou l'externe ; journal des appels.
- **Sorties** : schéma validé, encodage avant affichage, pas d'exécution de code ou de SQL généré hors bac à sable.
- Prompt système supposé public : ni secret, ni règle de sécurité qui en dépende.
- Quotas par utilisateur et plafond de dépense.
- Décision sur des personnes (recrutement, crédit) : supervision humaine, biais mesurés, qualification AI Act.

## Livrables

Fiche de conception (tâche, patron, modèle, données, risques) ; prompts versionnés ; jeu et rapport d'évaluation datés, avec leur taille ; menaces LLM ; coût estimé et suivi ; limites et supervision humaine.
