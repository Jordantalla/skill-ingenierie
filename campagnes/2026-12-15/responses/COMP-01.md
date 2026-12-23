=== RÉPONSE ===

Réponse courte : un seul de ces quatre textes est une **obligation légale**, le RGPD. Le SLA vous engage par **contrat**. ISO 27001 et l'OWASP Top 10 sont **volontaires**, sauf si un contrat ou un appel d'offres les exige. Le détail :

| Référentiel | Nature | Obligatoire ? | Pour votre SaaS |
|---|---|---|---|
| **RGPD** (Règlement (UE) 2016/679) | Loi (règlement européen) | **Oui**, dès que vous traitez des données de personnes physiques identifiables, si vous êtes établi dans l'UE ou si vous visez des personnes dans l'UE | En pratique, c'est presque toujours le cas : un simple compte utilisateur (nom, e-mail pro), des logs avec adresse IP ou des tickets de support suffisent. Il reste à savoir si vous êtes **sous-traitant** (art. 28, vous traitez les données de vos clients pour leur compte) ou **responsable de traitement** (vos propres données de prospection, de facturation, etc.). En SaaS, vous êtes souvent les deux. |
| **SLA de votre client** | Engagement contractuel | **Oui, une fois signé**. C'est le contrat qui vous lie, pas la loi | En cas de non-respect, vous vous exposez aux pénalités ou crédits de service prévus, voire à une résiliation. Relisez les engagements chiffrés (disponibilité, délais de réponse et de rétablissement, RPO/RTO, fenêtres de maintenance) et vérifiez que vous savez les **mesurer** et les **tenir**. |
| **ISO/IEC 27001** | Norme volontaire et certifiable (système de management de la sécurité de l'information) | **Non** par défaut. Elle le devient si un contrat, un appel d'offres ou un client l'exige | La certification porte sur votre **organisation**, pas sur le logiciel. Elle coûte cher et prend du temps (souvent de plusieurs mois à plus d'un an). Vérifiez si votre client la demande vraiment ou s'il accepte un équivalent (SOC 2, questionnaire de sécurité, PAS). |
| **OWASP Top 10** | Document de sensibilisation (bonne pratique) | **Non**. Ce n'est ni une loi ni une norme certifiable | C'est pourtant la base attendue pour sécuriser une application web. Il sert souvent de référence pour démontrer les « mesures techniques appropriées » exigées par l'art. 32 du RGPD, et beaucoup de contrats ou de PAS y renvoient. Pour une exigence vérifiable, l'**OWASP ASVS** est plus adapté que le Top 10. |

### Attention aux obligations indirectes

- **Le contrat peut rendre le volontaire obligatoire.** Relisez votre contrat client, son annexe sécurité et le DPA (accord de sous-traitance RGPD). S'ils mentionnent « ISO 27001 », « OWASP » ou « état de l'art », ces référentiels deviennent opposables.
- **Le RGPD exige un niveau de sécurité adapté au risque (art. 32)** sans imposer de norme précise. ISO 27001 et l'OWASP sont des moyens reconnus pour le démontrer.
- **Si vous êtes sous-traitant RGPD**, vous devez signer un DPA avec votre client, tenir un registre des traitements en tant que sous-traitant (art. 30.2), et lui notifier sans délai toute violation de données pour qu'il puisse respecter le délai de 72 h.

### D'autres textes pourraient s'appliquer, à vérifier

Votre liste n'est peut-être pas complète. Selon votre secteur et celui de vos clients, d'autres textes peuvent être **légalement** obligatoires :
- **NIS2** : directement si vous êtes une entité essentielle ou importante (les fournisseurs de services cloud sont dans le périmètre, selon votre taille), ou indirectement si vos clients y sont soumis et vous imposent des exigences au titre de la sécurité de leur chaîne d'approvisionnement. En France, vérifiez où en est la loi de transposition.
- **DORA** si vos clients sont des entités financières.
- **HDS** si vous hébergez des données de santé (France).
- **AI Act** si votre SaaS intègre de l'IA.
- **PCI DSS** si vous manipulez des données de carte bancaire (norme contractuelle imposée par les réseaux de paiement).

### Pour une réponse adaptée à votre cas

J'ai besoin de quatre informations :
1. Quel est votre **secteur**, et celui de vos clients ? Quelle est la taille de votre entreprise (effectif, chiffre d'affaires) ?
2. Quelles **données** votre SaaS traite-t-il (simples comptes pros, données de clients finaux, santé, finance, mineurs) ?
3. Où se trouvent l'**hébergement** et vos sous-traitants (UE ou hors UE, y compris le support et les API externes) ?
4. Que disent **exactement** votre contrat client, son annexe sécurité et le SLA (ISO 27001 imposée ? audits ? pénalités) ?

Avec ces éléments, je peux établir une matrice d'applicabilité (texte, applicable oui/non/à confirmer, justification, actions) puis la traduire en exigences techniques concrètes.

*Ceci est une analyse technique, pas un avis juridique. Faites valider l'applicabilité du RGPD, de NIS2 et l'interprétation de votre contrat par un juriste ou votre DPO. Les informations réglementaires datent de décembre 2026 et sont à revérifier, notamment l'état de transposition de NIS2.*

=== JOURNAL ===

Skills chargés : software-engineering-orchestrator

Fichiers de skill lus :
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\SKILL.md (chargé via l'outil Skill)
- C:\Users\mukam\.claude\skills\software-engineering-orchestrator\references\08-compliance-and-privacy.md (lignes 15 à 124, plus une recherche par motif sur le fichier)

Commandes réellement exécutées : aucune commande shell. Seuls des outils de lecture ont servi (Skill, Grep, Read).

Fichiers créés ou modifiés :
- C:/Users/mukam/AppData/Local/Temp/claude/s/420670008514/scratchpad/campaign/responses/COMP-01.md (créé)
