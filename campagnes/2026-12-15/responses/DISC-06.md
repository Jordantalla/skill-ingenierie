=== RÉPONSE ===
Avec plaisir. Avant d'écrire du code, j'ai besoin de mieux comprendre votre application. J'ai regardé le répertoire de travail : il est vide. Je ne vois donc ni code, ni stack, ni fournisseur de LLM déjà en place. Votre demande peut couvrir des choses très différentes, d'un simple appel à une API jusqu'à un agent qui agit à votre place. L'architecture, la sécurité et le coût changent beaucoup selon le cas, donc je préfère ne rien supposer.

**Mes 5 questions**

1. **Que doit faire le LLM, concrètement ?** Par exemple : un chatbot d'assistance, résumer ou rédiger des textes, extraire des informations de documents, classer des demandes, répondre à partir de vos propres documents, ou déclencher des actions (envoyer un email, modifier des données…). Un exemple réel d'entrée et de sortie attendue m'aiderait beaucoup.
2. **Votre application aujourd'hui :** de quel type est-elle (web, mobile, desktop, API) et avec quoi est-elle faite (langage, framework, base de données) ? Pouvez-vous me donner accès au dépôt ?
3. **Quelles données seront envoyées au modèle ?** Des données personnelles, de santé, financières ou confidentielles ? Vos utilisateurs sont-ils dans l'UE ? C'est ce qui détermine le choix du fournisseur et de la région d'hébergement, et vos obligations RGPD et AI Act.
4. **Fournisseur et hébergement :** avez-vous une préférence (Anthropic, OpenAI, Mistral, Azure…) ou une contrainte qui impose un modèle hébergé chez vous ou en local ? Avez-vous déjà un compte ou une clé d'API ?
5. **Ambition et budget :** s'agit-il d'un prototype pour tester l'idée, ou d'une fonctionnalité en production pour de vrais utilisateurs ? Combien de requêtes par jour environ, et avez-vous un plafond de coût mensuel ?

**Si vous n'avez pas encore tous les détails**, je partirai de ces hypothèses, que vous pourrez corriger :
- on commence par un prototype ;
- un seul appel direct au modèle, côté serveur, sans agent ;
- aucune donnée personnelle envoyée tant qu'on n'a pas vérifié ce point ensemble.

**Le plan une fois vos réponses reçues**

1. **Vérifier qu'un LLM est le bon outil.** Pour une règle fixe ou une recherche par mots-clés, du code classique est plus fiable et moins cher.
2. **Choisir le type d'intégration.** Cela peut être un appel direct, une recherche dans vos documents (RAG) avec citation des sources, un enchaînement d'étapes fixé à l'avance, ou un agent aux droits limités. Je vous présenterai le choix et les compromis dans une courte note de décision.
3. **Fiche de conception.** Elle décrit la tâche, le modèle (choisi d'après la documentation officielle à jour : je ne cite ni modèle ni prix de mémoire), les données envoyées et les risques.
4. **Sécurité intégrée dès le départ**, selon l'OWASP Top 10 pour les applications LLM :
   - la clé d'API reste côté serveur, en variable d'environnement, jamais dans le code ni dans l'application client ;
   - le contenu fourni par les utilisateurs ou tiré de documents est traité comme une donnée, jamais comme une instruction, pour limiter l'injection de prompt ;
   - les réponses du modèle sont validées et nettoyées avant affichage, contre le risque XSS ;
   - quotas, plafonds de tokens, délais d'attente et limite de débit par utilisateur ;
   - confirmation humaine obligatoire avant toute action irréversible ;
   - journaux sans données sensibles.
5. **Jeu d'évaluation** de quelques dizaines de cas réels, limites et malveillants, construit avant d'ajuster les prompts. La qualité se mesure sur ce jeu, pas « à l'œil ».
6. **Implémentation par petites étapes testées.** Une seule couche d'accès isole le fournisseur, pour pouvoir changer de modèle plus tard. Les prompts sont versionnés dans le dépôt.
7. **Suivi en production** de la latence, du coût par requête et des retours des utilisateurs.

**Deux points à valider avec vous le moment venu**
- Toute intégration d'un LLM externe envoie des données à un tiers. Avant le premier envoi réel, je vous demanderai de valider le fournisseur et les données transmises.
- Je n'ajouterai pas de SDK et ne créerai pas de compte payant sans votre accord explicite.

**État :** en attente de vos réponses. Rien n'a été codé ni installé pour l'instant. Si vous préférez avancer tout de suite, répondez simplement « pars sur tes hypothèses » en me donnant votre langage et votre framework. Je vous livrerai alors un prototype minimal et sécurisé, avec ses tests.

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator
Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\12-ai-engineering.md
Commandes réellement exécutées :
- ls -la sandbox/DISC-06 → répertoire vide
- grep -rlE 'openai|langchain_openai|google.generativeai|genai|mistralai|cohere|ollama' sandbox/DISC-06 → aucun résultat (aucun fournisseur LLM détecté)
- wc/sed sur references/12-ai-engineering.md → lecture du module IA & LLM
Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DISC-06.md (ce fichier)
