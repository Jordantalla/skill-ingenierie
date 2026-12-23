# Système de notifications push, email et SMS pour 10 millions d'utilisateurs

## L'essentiel

Je recommande **un service unique et modulaire** : une API, des workers séparés par canal et par priorité, PostgreSQL et une file de messages gérée. L'envoi final passe par des prestataires : APNs et FCM pour le push, un prestataire d'emails et deux prestataires SMS.

À cette échelle, ni microservices, ni Kafka, ni sharding ne sont nécessaires au départ. Les vraies difficultés sont ailleurs :

1. **Une campagne ne doit jamais retarder un code de connexion.** Les files, workers et quotas sont donc séparés.
2. **Les prestataires limitent le débit et tombent en panne.** Il faut réguler, réessayer et basculer.
3. **L'envoi « exactement une fois » est impossible** avec un prestataire externe. Il faut choisir, par type de message, entre un risque de doublon et un risque de perte.
4. **Le SMS domine le coût** et attire la fraude.

C'est une conception : rien n'a été développé ni testé en charge. Les volumes ci-dessous sont mes hypothèses, à remplacer par les vôtres.

## 1. Questions qui peuvent changer la conception

1. Quels types de messages : codes de connexion, transactionnel, marketing ? Dans quelles proportions ?
2. En combien de temps une campagne doit-elle toucher tout le monde ? C'est ce qui fixe la pointe.
3. Dans quels pays, surtout pour les SMS ? Cela change le coût, les règles et les prestataires.
4. Quel cloud, quelles compétences dans l'équipe, et quel budget SMS mensuel ?

## 2. Périmètre et objectifs

**Niveau visé : production**, car des connexions et des données personnelles à grande échelle en dépendent. Cela impose modèle de menace, tests en CI, supervision, retour arrière et restauration testée.

| Exigence | Critère d'acceptation provisoire |
|---|---|
| Envoi transactionnel | 99 % remis au prestataire en moins de 5 s, même pendant une campagne |
| Campagne push | 10 M d'utilisateurs en 30 min, avec pause et annulation effectives en moins de 1 min |
| Préférences | Un désabonnement s'applique à tout lot traité ensuite, même si la campagne est lancée |
| Pas de double demande | Deux appels avec la même clé d'idempotence créent une seule notification |
| Message périmé | Un code expiré n'est jamais envoyé |
| Disponibilité de l'API | 99,9 % par mois |
| Reprise | Perte d'une zone : aucune demande acceptée perdue, retour en moins de 30 min |

L'objectif porte sur la **remise au prestataire** : la réception finale dépend des opérateurs et des téléphones.

**Hors périmètre initial** : éditeur visuel de campagnes, segmentation avancée, tests A/B, WhatsApp, multi-région.

## 3. Estimation

Hypothèses : par jour, 30 M de push, 5 M d'emails et 200 000 SMS ; 1,5 appareil par utilisateur.

| Grandeur | Calcul | Résultat |
|---|---|---|
| Notifications, moyenne | 35,2 M ÷ 86 400 | ≈ 410/s |
| Envois réels, appareils compris | 50,2 M ÷ 86 400 | ≈ 580/s, soit ≈ 2 900/s en pointe ×5 |
| **Campagne push** | 15 M d'appareils en 30 min | **≈ 8 300 envois/s** |
| Même campagne en 10 min | 15 M ÷ 600 | 25 000 envois/s |
| Campagne email | 10 M en 4 h, 50 Ko chacun | ≈ 700/s, ≈ 280 Mbit/s |
| Requêtes push simultanées | 8 300/s × 100 ms | ≈ 830 : quelques workers suffisent |
| Suivi des envois | 50,2 M × 500 octets | ≈ 25 Go/jour |
| Conservation 30 jours | + 30 % d'index | ≈ 1 To par copie |

Deux conséquences :
- Les campagnes, et non le trafic quotidien, dimensionnent le système.
- On ne stocke pas le corps des emails (≈ 250 Go/jour), seulement la version du modèle et ses paramètres.

## 4. Architecture

```text
 Services internes          Équipe marketing        Application mobile/web
        │                          │                          │
        ▼                          ▼                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│ API : authentification, validation, quotas, idempotence             │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
     PostgreSQL (principal + secours synchrone dans une autre zone)
     notifications, campagnes, préférences, appareils, envois, outbox
                │ relais outbox / découpage des campagnes
                ▼
┌─────────────────── files séparées par canal ────────────────────────┐
│   critique (codes)    │    transactionnel    │    campagne          │
└───────────────┬─────────────────────────────────────────────────────┘
                ▼
 Workers par canal et priorité ◄──► Redis (débit, plafonds)
 préférences → expiration → modèle → envoi
                │
   ┌────────────┼──────────────┐
   ▼            ▼              ▼
APNs/FCM   Prestataire     SMS A ⇄ SMS B
             email
   └────────────┼──────────────┘
                ▼ retours : remis, rejeté, plainte
      Réception des webhooks → file → suivi des envois
```

**Frontières de confiance** : Internet → API, prestataires → webhooks, workers → prestataires. Base, files et Redis restent sur un réseau privé.

### Envoi d'un message transactionnel

1. L'appelant envoie `POST /v1/notifications` avec une clé d'idempotence.
2. L'API écrit la notification **et** l'entrée d'outbox dans une même transaction, puis répond `202`.
3. Elle publie aussitôt après validation. Un processus de rattrapage republie ce qui reste après quelques secondes : une demande acceptée n'est pas perdue si la file est indisponible.
4. Le worker vérifie préférences et expiration, réserve l'envoi en base, puis appelle le prestataire.
5. Le webhook du prestataire met à jour le statut.

### Envoi d'une campagne

1. L'audience est parcourue par tranches d'identifiants et découpée en lots de 500, soit 20 000 messages au lieu de 10 millions.
2. La progression est enregistrée, ce qui permet une reprise après incident.
3. Avant chaque lot, le worker relit l'état de la campagne et les préférences des destinataires.
4. Le débit est lissé pour respecter les quotas et protéger votre application de l'afflux d'ouvertures.

## 5. Choix structurants

### Doublon ou perte ?

Si un worker s'arrête juste après l'appel au prestataire, on ignore si le message est parti.

| Type | Résultat incertain | Raison |
|---|---|---|
| Code de connexion, alerte de sécurité | Réessayer s'il n'est pas expiré | Un doublon gêne moins qu'une connexion bloquée |
| Transactionnel | Réessayer | Même raison |
| Marketing | **Ne pas réessayer** | Un doublon coûte plus qu'une perte |

La réservation utilise un identifiant déterministe (notification + destinataire + canal + appareil) et une contrainte d'unicité. Pour le push, un identifiant de regroupement remplace le doublon à l'écran. Si le prestataire accepte une clé d'idempotence, on la transmet.

### Reprise et basculement

- Réessai avec délai croissant et aléatoire, seulement sur erreur temporaire, et jamais après expiration. Ensuite : file d'échecs surveillée et rejouable.
- Erreur définitive : appareil désactivé si le jeton est invalide, adresse bloquée après un rejet définitif ou une plainte.
- **SMS** : bascule automatique de A vers B si les erreurs ou la latence dépassent un seuil.
- **Email** : second prestataire possible, mais il doit recevoir du trafic régulier pour garder sa réputation d'envoi.
- **Push** : APNs et FCM n'ont pas d'équivalent direct. Seuls les messages critiques basculent vers le SMS, faute d'accusé de réception **de l'application** ; « accepté par FCM » ne veut pas dire « reçu ».

### Cohérence

| Opération | Garantie |
|---|---|
| Création, idempotence, réservation d'envoi | Forte : transaction et contrainte unique |
| Préférences et désabonnement | Forte : lecture sur la base principale au moment de l'envoi |
| Statuts de livraison | À terme : les webhooks arrivent en retard et dans le désordre, donc un statut ne recule jamais |
| Statistiques de campagne | À terme : quelques minutes de retard acceptées |

## 6. Données et API

| Table | Accès principal | Points clés |
|---|---|---|
| `contact` | par utilisateur | copie de l'email et du téléphone, synchronisée depuis le service des comptes |
| `device` | par utilisateur | jeton unique, plateforme, dernière activité |
| `preference` | par utilisateur, canal, catégorie | preuve, date et origine du consentement |
| `notification` | par identifiant | modèle, paramètres, priorité, expiration |
| `campaign` | par état | audience, débit, progression |
| `delivery` | par identifiant ; par utilisateur et date | statut, prestataire, référence externe |
| `idempotency_key` | par appelant et clé | empreinte du contenu, purge après 7 jours |
| `outbox` | éléments non publiés | purge après publication |

`delivery` est partitionnée par **date de création de la notification**, transportée dans chaque message. L'unicité reste donc valable si un réessai a lieu le lendemain, et la purge consiste à supprimer une partition.

```http
POST   /v1/notifications                 Idempotency-Key obligatoire
GET    /v1/notifications/{id}
POST   /v1/campaigns
POST   /v1/campaigns/{id}/approve | pause | cancel
PUT    /v1/me/devices/{deviceId}
DELETE /v1/me/devices/{deviceId}
GET    /v1/me/preferences
PATCH  /v1/me/preferences
POST   /v1/webhooks/{provider}
```

```json
{
  "userId": "0198…",
  "category": "order_shipped",
  "templateId": "order-shipped",
  "params": { "orderNumber": "A-1042" },
  "expiresAt": "2027-01-15T10:00:00Z"
}
```

L'appelant choisit une **catégorie**, pas une priorité ni un numéro de téléphone. La configuration du service en déduit priorité et canaux ; sinon, tout finit « critique ».

## 7. Sécurité et vie privée

| Point d'entrée | Anonyme | Utilisateur | Service interne | Marketing | Approbateur |
|---|---|---|---|---|---|
| Créer une notification | 401 | 403 | catégories autorisées | 403 | 403 |
| Lire une notification | 401 | 403 | les siennes, sinon 404 | 403 | 403 |
| Appareils et préférences | 401 | **les siens** | 403 | 403 | 403 |
| Créer une campagne | 401 | 403 | 403 | oui | oui |
| Approuver une campagne | 401 | 403 | 403 | 403 | oui, sauf la sienne |
| Suspendre ou annuler | 401 | 403 | 403 | les siennes | oui |
| Webhook | signature valide exigée | – | – | – | – |

| Menace | Mesure |
|---|---|
| **Fraude aux SMS** : numéros surtaxés, demandes en masse | Plafonds par numéro, compte, IP et pays ; pays autorisés ; budget quotidien avec coupure |
| Envoi massif par erreur ou compte volé | Double validation, envoi test, estimation du volume et du coût, arrêt d'urgence, MFA |
| Faux webhook | Signature sur le corps brut, horodatage borné, traitement idempotent |
| Contenu injecté dans un modèle | Échappement selon le canal, liens limités à vos domaines |
| Fuite de codes ou de coordonnées | Paramètres sensibles chiffrés dans la base et les files, absents des journaux ; aucun code en clair dans le suivi |
| Jeton push resté lié à l'ancien compte | Rattachement supprimé à la déconnexion et au changement de compte |

**RGPD**, applicable si vous visez des personnes dans l'UE :
- marketing par push, email ou SMS : consentement ou exception applicable à faire valider par votre DPO ;
- désabonnement simple, avec preuve et date de consentement ;
- contrats avec chaque prestataire et transferts hors UE identifiés ;
- effacement couvrant appareils, contacts et historique ;
- 30 jours de suivi détaillé, puis agrégats : durée à confirmer. L'opportunité d'une analyse d'impact (AIPD) est aussi à examiner.

## 8. Pannes

| Panne | Effet | Détection | Réaction | Perte |
|---|---|---|---|---|
| PostgreSQL principal | API indisponible pendant la bascule | sondes, erreurs | secours synchrone ; l'appelant réessaie avec la même clé | aucune demande acceptée, si une seule zone tombe |
| File indisponible | envois retardés | âge de l'outbox | rattrapage au retour | aucune |
| Redis indisponible | débit réduit | erreurs, latence | limites locales prudentes ; campagnes en pause | compteurs seulement |
| Prestataire SMS arrêté ou **lent** | codes retardés | latence, taux de remise | délai court, coupe-circuit, bascule vers B | doublons possibles |
| APNs ou FCM | push retardés | taux d'erreur | réessai ; SMS pour le critique | messages expirés |
| Webhooks interrompus | statuts figés | chute du volume | réconciliation via l'API du prestataire, si elle existe | statuts éventuels |
| Suppression accidentelle en base | données perdues, secours compris | contrôles, alerte | restauration à un instant donné, testée régulièrement | selon le point restauré |

**Premières limites attendues :**
1. À l'extérieur, les quotas des prestataires. Demandez confirmation écrite d'au moins 8 300 push/s.
2. À l'intérieur, la table `delivery` : jusqu'à ≈ 17 000 écritures de lignes/s pendant une campagne (réservation puis statut). Les écritures groupées sont indispensables et ce point est **le premier à tester en charge**.

**Alertes prioritaires** : âge du plus ancien message critique, taux de remise par prestataire et pays, dépense SMS horaire, volume de la file d'échecs, taux de plaintes email.

## 9. Décisions et alternatives

| Décision | Alternative écartée | Quand la revoir |
|---|---|---|
| Orchestration développée en interne, envoi acheté | Plateforme complète : plus rapide, mais coût souvent lié au volume et données chez un tiers | Peu de développeurs ou besoin surtout marketing : **comparez un devis avant de construire** |
| Service modulaire, workers déployés à part | Microservices par canal : exploitation plus lourde sans gain de débit | Équipes distinctes qui se bloquent |
| File gérée | Kafka : réessais différés et priorités moins naturels | Plusieurs consommateurs ont besoin de rejouer les événements |
| PostgreSQL partitionné | Base NoSQL : plus d'écritures, moins de contraintes et de transactions | Écritures durables à plus de 70 % de la capacité **mesurée** |
| Une région, plusieurs zones | Multi-région actif/actif : conflits et coût | Exigence légale ou reprise après perte d'une région |

**Langage : Java (Spring Boot) ou Go.** Les deux tiennent ce débit, dominé par des attentes réseau. Je prendrais Java par défaut pour ses bibliothèques et le recrutement ; Go si votre équipe le maîtrise déjà, pour ses déploiements légers. Les compétences de l'équipe doivent trancher.

**Seuils d'évolution :**
- statistiques qui ralentissent la base → copie dans une base analytique ;
- limite de `delivery` atteinte malgré les écritures groupées → sortir d'abord l'historique d'envoi de PostgreSQL ;
- campagne exigée en 10 min → revoir quotas, workers et stockage pour 25 000 envois/s.

**Coût dominant : le SMS.** À un tarif *purement illustratif* de 0,05 €, 200 000 SMS/jour coûtent **≈ 300 000 €/mois**. Remplacer des SMS par du push ou une application d'authentification rapporte donc bien plus qu'optimiser les serveurs.

## 10. Mise en œuvre

| Étape | Contenu | Condition de passage |
|---|---|---|
| 1. Transactionnel | API, outbox, préférences, push et email, supervision | Aucune demande acceptée perdue quand on arrête file et workers |
| 2. SMS critique | Deux prestataires, plafonds, bascule | Panne simulée du prestataire A sans dépasser l'objectif de délai |
| 3. Campagnes | Découpage, débit, approbation, arrêt d'urgence | 10 M de destinataires simulés avec trafic critique simultané |
| 4. Ouverture | 1 %, 10 %, puis 100 % | Objectifs tenus à chaque palier |

Commencez dès l'étape 1 la **montée progressive du volume email**, avec SPF, DKIM et DMARC et des sous-domaines distincts pour transactionnel et marketing. Un nouveau domaine ne peut pas envoyer 10 millions d'emails dès le premier jour.

Tests à automatiser en plus de la charge :
- accès aux préférences d'un autre utilisateur → 404, sans modification ;
- 50 appels simultanés avec la même clé → une seule notification ; même clé avec un autre contenu → 409 ;
- webhook falsifié, périmé ou rejoué → aucun effet ;
- désabonnement pendant une campagne → aucun envoi dans les lots suivants ;
- arrêt d'un worker entre l'envoi et l'enregistrement → règle du §5 respectée.

## Prochaine étape

Donnez-moi surtout la **répartition des messages** et le **délai maximal d'une campagne**. J'ajusterai le dimensionnement, puis nous pourrons commencer par l'étape 1 et un test de charge de la table `delivery`, le point technique le plus incertain.
