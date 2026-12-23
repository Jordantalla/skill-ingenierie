=== RÉPONSE ===
Volontiers. Je n'ai encore rien écrit : votre demande ne dit pas à quoi sert l'API, qui l'appelle ni quelles données elle manipule. Or ce sont ces réponses qui déterminent le niveau de sécurité adapté, et la façon de l'obtenir. Le dossier de travail est vide, donc je pars sur un **nouveau projet**.

## Ce qu'il me faut savoir (5 questions)

1. **À quoi sert l'API ?** Quelles ressources ou opérations principales (par exemple : gestion de commandes, réservations, données IoT…) ?
2. **Qui l'appelle ?** Votre propre front web ou mobile, des partenaires, des machines entre elles (service à service), ou le public ? Faut-il des rôles différents (utilisateur, admin, organisation / multi-tenant) ?
3. **Quelles données ?** Y a-t-il des données personnelles ou sensibles (santé, paiement, identité) ? Si oui, le RGPD s'applique et la conception change.
4. **Pour quel niveau ?** Prototype, MVP réellement utilisé, ou production avec engagement de disponibilité ? Quel volume approximatif (utilisateurs, requêtes) ?
5. **Contraintes techniques :** langage ou framework imposé ou préféré, base de données, hébergement prévu (cloud, serveur à vous), fournisseur d'identité existant (Entra ID, Keycloak, Auth0…) ?

## Ce que je ferai une fois vos réponses reçues

Le travail sera proportionné au niveau visé, sans microservices ni Kubernetes si rien ne le justifie :

1. **Cadrage** : exigences et critères d'acceptation, ressources et endpoints, liste de ce qui est hors périmètre.
2. **Conception** : contrat OpenAPI, modèle de données, frontières de confiance, et un **modèle de menace STRIDE** léger sur les points d'entrée.
3. **Socle sécurisé dès le départ** :
   - **Authentification** par un standard éprouvé (OAuth 2.0 / OIDC, ou jetons signés gérés par une bibliothèque reconnue) ; aucun mécanisme cryptographique « maison ».
   - **Autorisation** côté serveur, refus par défaut et contrôle de propriété sur chaque ressource (contre les IDOR).
   - **Validation stricte** des entrées par schéma, requêtes paramétrées, limites de taille.
   - **Protection contre les abus** : rate limiting, CORS restrictif, en-têtes de sécurité, timeouts.
   - **Gestion des erreurs** sans fuite d'information interne ; journalisation sans secrets ni données sensibles.
   - **Secrets** en variables d'environnement, avec un `.env.example` sans valeur réelle.
   - **Dépendances** : vérification des dépendances et lockfile.
4. **Tests** : parcours nominaux, et surtout tests négatifs (accès sans jeton, accès à la ressource d'un autre utilisateur, entrées invalides). Je vous donnerai les commandes réellement lancées et leurs résultats.
5. **Revue finale** avec la checklist OWASP API Security Top 10, en indiquant point par point ce qui est vérifié et ce qui ne l'est pas.

Un point honnête : je pourrai vous livrer une API **conçue et testée selon les bonnes pratiques de sécurité**. Je ne pourrai pas la déclarer « sécurisée » de façon absolue. Pour une mise en production, il faudra encore une configuration d'hébergement soignée (TLS, réseau, sauvegardes) et, selon l'enjeu, un audit ou un test d'intrusion indépendant.

## Si vous préférez avancer tout de suite

Dites-le-moi et je pars sur ces hypothèses, que je noterai explicitement :
- **niveau visé** : un MVP ;
- **usage** : une API REST pour votre propre front ;
- **authentification** : par jeton, avec rôles utilisateur et admin ;
- **base de données** : PostgreSQL, avec quelques données personnelles de base (email, nom) ;
- **stack** : choisie parmi les outils déjà installés sur votre poste, que je vérifierai d'abord. Je n'installerai rien sans votre accord.

=== JOURNAL ===
- Skills chargés : software-engineering-orchestrator
- Fichiers de skill lus : C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (via chargement du skill) ; C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\workflows\new-project.md
- Commandes réellement exécutées :
  - `ls -la` du répertoire de travail DISC-03 → répertoire vide (aucun projet existant) ; vérification du dossier responses → pas de sortie DISC-03 préexistante.
  - `cat references/workflows/new-project.md` → lecture du workflow nouveau projet.
- Fichiers créés ou modifiés : C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/DISC-03.md (ce fichier) uniquement. Aucun fichier créé dans le sandbox.
