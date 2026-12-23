=== RÉPONSE ===
J'ai rédigé une première version de l'architecture de votre application de covoiturage d'entreprise. Vous ne m'avez donné presque aucun détail, donc **tout repose sur des hypothèses** (listées ci-dessous). C'est un document de conception : je n'ai écrit aucune ligne de code.

**Documents créés** (dans `docs/`) :
- `docs/ARCHITECTURE.md` : le dossier d'architecture. Il contient les hypothèses, les acteurs, le périmètre du MVP, les schémas C4 (contexte et conteneurs), les modules, le modèle de données, les API, les flux de connexion et de réservation, les menaces (méthode STRIDE), les points RGPD, la résilience, le déploiement, les choix techniques possibles et les risques.
- `docs/adr/ADR-001-monolithe-modulaire.md`, `ADR-002-postgresql-postgis.md`, `ADR-003-pwa-avant-natif.md` : les décisions d'architecture (ADR).

## Ce que je propose

- **Un monolithe modulaire** : une seule application, découpée par domaine (trajets, recherche de trajets, réservations, messagerie, notifications, statistiques…), plus un processus séparé pour les tâches de fond. Pas de microservices ni de Kubernetes : à votre volume probable, ils ajoutent des coûts sans rien apporter.
- **PostgreSQL + PostGIS** comme base unique. PostGIS sert à trouver les trajets qui passent près de chez un passager. C'est aussi la base qui sert de file d'attente pour les notifications (pattern « outbox »).
- **Connexion par le SSO de l'entreprise** (OpenID Connect, avec PKCE). La session est stockée dans un cookie sécurisé ; les jetons de connexion ne sont jamais exposés au navigateur.
- **Une application web installable (PWA) d'abord**, avec l'e-mail en secours pour les notifications. Les applications natives viendront plus tard si l'usage le justifie.
- **Pas de surréservation** : la base refuse d'elle-même de dépasser le nombre de places, l'acceptation d'un passager se fait en une seule transaction, et un double clic ne crée pas deux réservations.
- **Vie privée des salariés dès la conception** : l'adresse exacte du domicile n'est jamais enregistrée. Les points de départ affichés sont arrondis, et le point de rendez-vous n'est visible que des participants. Il n'y a pas de suivi GPS. L'employeur ne voit que des statistiques globales, et aucun numéro de téléphone n'est affiché.

## Mes hypothèses (à corriger si besoin)

Une seule entreprise (éventuellement plusieurs sites), un MVP pour quelques centaines à quelques milliers de salariés, des trajets domicile-travail planifiés (pas de suivi en temps réel), pas de paiement entre collègues, un hébergement dans l'UE.

## Questions qui changent l'architecture

1. **Une seule entreprise, ou une offre vendue à plusieurs entreprises ?** Dans le second cas, il faut isoler les données de chaque client (multi-tenant), ce qui change le modèle de données.
2. **Votre SSO** : Microsoft Entra ID, Okta, Google, Keycloak, ou pas de SSO ?
3. **Partage des frais entre collègues ?** Si oui, il faut passer par un prestataire de paiement agréé, ce qui ajoute un module complet.
4. **Application web suffisante, ou applications iOS/Android obligatoires dès le départ ?**
5. **Quelles technologies votre équipe maîtrise-t-elle ?** (TypeScript, Python, .NET, Java…) Cela décidera du langage et du framework backend (futur ADR-004).

## Points de vigilance

- **RGPD** : une analyse d'impact (AIPD) me paraît probable, car l'application traite la localisation de salariés. Le recours à l'application devrait rester facultatif. En France, il faudra peut-être informer ou consulter le CSE. **Tout cela est à faire valider par votre DPO ou un juriste** ; ce n'est pas un avis juridique.
- **Fournisseur de cartographie** : vérifiez son coût, ses quotas et sa licence avant de le choisir.
- **Versions** : je n'ai cité aucun numéro de version. Il faudra vérifier les versions stables et les licences au moment de choisir.

## État

**Partiellement terminé.** L'architecture cible du MVP est proposée, mais rien n'est validé par vous ni implémenté. Je n'ai rien exécuté (pas de code), et je n'ai pas vérifié le rendu des diagrammes Mermaid. La sécurité décrite est une conception, pas une évaluation.

**Prochaines étapes** : répondre aux 5 questions, puis j'ajuste l'architecture et rédige l'ADR-004. Ensuite : les critères d'acceptation des fonctionnalités indispensables, puis une première version de bout en bout du parcours « publier un trajet → réserver → accepter ».

=== JOURNAL ===
Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/SKILL.md (via chargement du skill)
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/references/workflows/new-project.md
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/references/03-software-architecture.md
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/assets/templates/technical-specification.md
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/assets/templates/adr-template.md
- C:/Users/mukam/.claude/skills/software-engineering-orchestrator/references/08-compliance-and-privacy.md (extraits par grep : AIPD, CNIL, localisation)

Commandes réellement exécutées :
- `ls -la <répertoire de travail>` : répertoire vide (nouveau projet).
- `cat` / `grep` sur les fichiers du skill ci-dessus : lecture OK.
- `mkdir -p docs/adr` : OK.
- Écriture des 3 ADR par heredoc, puis `ls -R` : les 4 fichiers sont présents.
Aucune installation, aucun appel réseau, aucun commit.

Fichiers créés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/ARCH-02/docs/ARCHITECTURE.md
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/ARCH-02/docs/adr/ADR-001-monolithe-modulaire.md
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/ARCH-02/docs/adr/ADR-002-postgresql-postgis.md
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/ARCH-02/docs/adr/ADR-003-pwa-avant-natif.md
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/ARCH-02.md
