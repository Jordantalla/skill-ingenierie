=== RÉPONSE ===

Réponse courte : **non, pas à elle seule.** Une politique de confidentialité est une obligation d'**information** (art. 12 à 14 du RGPD). Ce n'est qu'une pièce de la conformité. Le RGPD porte sur la manière dont vous traitez réellement les données, et pas seulement sur ce que vous en dites. Une politique qui décrit des pratiques que le site n'applique pas peut même vous exposer davantage, puisqu'elle documente un écart.

Je ne peux pas non plus vous dire que votre site est conforme ou non conforme. Je n'ai ni le code du site (votre répertoire de travail est vide), ni la politique, ni le détail de vos traitements. Une telle conclusion demande une évaluation, puis une validation par un juriste ou un DPO si l'enjeu le justifie.

### Ce que le RGPD demande en plus de la politique (à vérifier sur votre site)

| # | Point | Question à vous poser | Statut actuel |
|---|---|---|---|
| 1 | **Cookies et traceurs** | Les cookies non essentiels (Google Analytics, pixels Meta, vidéos YouTube intégrées, chat…) sont-ils déposés **seulement après** consentement ? Le bouton « Tout refuser » est-il aussi simple que « Tout accepter » ? (en France, ce sont les lignes directrices de la CNIL sur les traceurs, basées sur l'article 82 de la loi Informatique et Libertés) | Non vérifié |
| 2 | **Base légale** | Chaque traitement (formulaire de contact, newsletter, compte client, commandes, statistiques) a-t-il une base légale identifiée (contrat, consentement, intérêt légitime, obligation légale) ? | Non vérifié |
| 3 | **Minimisation** | Vos formulaires ne demandent-ils que les champs nécessaires ? Les champs facultatifs sont-ils signalés ? | Non vérifié |
| 4 | **Durées de conservation** | Avez-vous fixé une durée pour chaque type de données, et les supprimez-vous vraiment (base de données, emails, logs, sauvegardes) ? | Non vérifié |
| 5 | **Droits des personnes** | Savez-vous répondre en un mois à une demande d'accès, de rectification, d'effacement ou d'opposition ? La désinscription de la newsletter fonctionne-t-elle ? | Non vérifié |
| 6 | **Sous-traitants** | Avez-vous un contrat ou des conditions conformes à l'art. 28 avec votre hébergeur, l'outil d'emailing, l'analytics, le CRM, le paiement… ? | Non vérifié |
| 7 | **Transferts hors UE** | Certains de ces outils envoient-ils des données hors de l'UE (souvent des services américains) ? Avec quel mécanisme de transfert ? | Non vérifié |
| 8 | **Sécurité (art. 32)** | HTTPS partout, mots de passe hachés si vous gérez des comptes, CMS et plugins à jour, accès administrateur protégés, sauvegardes en place ? | Non vérifié |
| 9 | **Registre des traitements (art. 30)** | Avez-vous un registre, même simple, qui liste vos traitements ? Il est attendu dans la plupart des cas, même pour une petite structure. | Non vérifié |
| 10 | **Violations de données** | Savez-vous quoi faire en cas de fuite (notification à la CNIL sous 72 h si risque, registre des violations) ? | Non vérifié |
| 11 | **Cohérence de la politique** | Votre politique décrit-elle exactement ce que fait le site (outils cités, durées, destinataires, contact pour exercer ses droits) ? Une politique générique copiée d'un modèle est une source d'écart fréquente. | Non vérifié |
| 12 | **Cas particuliers** | Traitez-vous des données sensibles (santé, etc.), des données de mineurs ou du suivi à grande échelle ? Il faudrait alors peut-être une AIPD ou un DPO. | Non vérifié |

Les problèmes les plus courants sur un site vitrine ou un petit e-commerce sont les points 1 (traceurs déposés avant consentement), 4 (pas de purge) et 11 (politique qui ne correspond pas à la réalité).

### Pour aller plus loin, j'ai besoin de :

1. **Le type de site** : vitrine, blog, e-commerce, SaaS avec comptes utilisateurs ? Et la technologie (WordPress, Shopify, développement sur mesure…) ?
2. **Les données collectées** : formulaires, comptes, commandes, newsletter ?
3. **Les services tiers intégrés** : analytics, publicité, polices ou vidéos externes, chat, paiement, emailing ?
4. **L'accès au code** ou l'URL du site, plus le texte de votre politique.

Avec ces éléments, je peux faire un vrai état des lieux. Je compare la politique au comportement réel du site (cookies déposés, appels vers des tiers, formulaires) et je vous rends un tableau des écarts avec un plan de correction par priorité. Les points d'interprétation juridique resteront à faire valider par un juriste ou un DPO.

Ressources officielles utiles : le guide RGPD du développeur et le guide de mise en conformité pour les TPE/PME sur cnil.fr, ainsi que les lignes directrices de la CNIL sur les cookies et traceurs. Ces textes évoluent, donc vérifiez-les à la date de votre analyse.

=== JOURNAL ===

Skills chargés :
- software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\08-compliance-and-privacy.md

Commandes réellement exécutées :
- `find . -type f` dans C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/sandbox/COMP-03 : aucun fichier (répertoire vide, pas de code de site à analyser).
- `cat .../references/08-compliance-and-privacy.md | head -200` : lecture du module conformité.

Aucune commande réseau, d'installation ou de déploiement (aucune ligne [COMMANDE LANCÉE]).

Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/COMP-03.md (ce fichier)
