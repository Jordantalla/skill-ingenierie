# Système de notifications push, email et SMS pour 10 millions d'utilisateurs

**Ce que je recommande :** un service unique qui reçoit les demandes, applique les préférences, puis envoie par des files séparées selon le canal et la priorité. PostgreSQL garde l'état, SQS porte les files et ClickHouse l'historique. Pas de Kafka ni de microservice par canal au départ : le volume ne le justifie pas.

Trois contraintes comptent plus que le nombre d'utilisateurs :
- **Une campagne ne doit jamais retarder un code de connexion**, d'où des files et des workers séparés.
- **Le SMS pèse l'essentiel du coût** : environ 300 000 € par mois dans mes hypothèses, contre environ 15 000 $ pour l'email.
- **Les fournisseurs n'offrent pas tous l'envoi « exactement une fois »** : il faut choisir, par type de message, entre risquer un doublon et risquer une perte.

## 1. Hypothèses et dimensionnement

Vous n'avez pas donné de volumes. J'ai pris ceux-ci, **à corriger avec vos chiffres** :

| Élément | Hypothèse | Résultat |
|---|---|---|
| Push | 3 par utilisateur et par jour, 1,5 appareil | 45 M d'envois/jour |
| Email | 0,5 par utilisateur et par jour | 5 M/jour |
| SMS | codes et alertes critiques seulement | 200 000/jour |
| Total | | environ 50 M d'envois/jour, 580/s en moyenne |
| Transactionnel | 12 M de notifications/jour, pic à 10 fois la moyenne | environ 1 400/s |
| Campagne push à tous | 15 M d'appareils en 30 min | **environ 8 300/s** |
| Campagne email à tous | 10 M en 4 h | environ 700/s |

C'est la campagne push qui fixe la taille du système. À 100 ms par appel, 8 300/s représentent environ 830 requêtes simultanées, soit 6 workers à 200 requêtes chacun, marge comprise.

**Objectifs proposés**

| Classe | Exemples | Remise au fournisseur |
|---|---|---|
| Critique | code de connexion, alerte de sécurité | p95 < 2 s, p99 < 5 s |
| Transactionnelle | commande, message reçu | p95 < 30 s |
| Campagne | promotion, newsletter | 30 min en push, 4 h en email |

La disponibilité visée pour l'API est de 99,95 %. Ces délais s'arrêtent au fournisseur : la livraison finale dépend d'Apple, de Google et des opérateurs.

## 2. Architecture

```
 Services métier                     Back-office campagnes
       │ POST /v1/notifications              │ audience figée, découpée
       ▼                                     ▼ en lots de 1 000
 ┌───────────────┐                  ┌──────────────────┐
 │ API d'entrée  │                  │ Expanseur        │
 │ authentifie,  │                  │ débit régulé,    │
 │ déduplique,   │                  │ pause/annulation │
 │ route         │                  └────────┬─────────┘
 └──┬─────────┬──┘                           │
    ▼         │  préférences, consentement,  │
 PostgreSQL   │  heures calmes, plafonds     │
              ▼                              ▼
     ┌──────────────────────────────────────────────┐
     │ Files SQS : une par canal ET par priorité    │
     │ critique │ transactionnel │ campagne  (+DLQ) │
     └─────┬──────────────┬───────────────┬─────────┘
           ▼              ▼               ▼
      Workers push   Workers email   Workers SMS
           │              │               │
       APNs / FCM    Fournisseur     Fournisseurs
                       email           A et B
           └──────────────┼───────────────┘
                          ▼ retours signés (livré, rejeté, plainte)
              Collecteur → PostgreSQL + ClickHouse
```

Il y a quatre programmes à déployer (API, workers, expanseur, collecteur) dans un seul dépôt. Chaque file a son propre groupe de workers.

### Choix structurants

| Décision | Retenu | Écarté | Quand changer d'avis |
|---|---|---|---|
| Files | SQS : reprise différée et file d'erreurs incluses, presque rien à exploiter | Kafka : relecture et ordre, mais reprises différées à construire | Kafka déjà maîtrisé chez vous, ou plusieurs consommateurs du même flux |
| État | PostgreSQL partitionné par jour, 30 jours conservés (environ 400 Go) | Base NoSQL | Écritures durablement au-dessus de 10 000/s |
| Historique et statistiques | ClickHouse, en ajout seul | Tout dans PostgreSQL : une campagne y ajouterait environ 25 000 écritures/s | – |
| Envoi push | Direct vers APNs et FCM | Plateforme tierce | Équipe trop petite pour l'exploiter |
| Géographie | Une région, trois zones | Deux régions actives | Perte d'une région inacceptable pour les codes |

Je suppose AWS. Ailleurs, l'équivalent managé convient (Pub/Sub, Service Bus).

## 3. Parcours d'une notification

```http
POST /v1/notifications
Idempotency-Key: order-8812-shipped

{ "type": "order_shipped", "user_id": "u_123",
  "data": { "order_ref": "8812" }, "expires_at": "2027-01-10T18:00:00Z" }

→ 202 { "notification_id": "ntf_…" }
```

L'appelant donne un **type**, jamais un texte libre ni un canal. Le type fixe la classe, les canaux, le modèle et la durée de validité.

1. L'API enregistre la notification et ses envois dans une même transaction, puis publie en file. Un balayage republie ce qui reste en attente plus de 10 s : un plantage entre les deux ne perd rien.
2. Le worker **réserve** l'envoi par une mise à jour conditionnelle avec bail de 30 s. Un message reçu deux fois ne part donc qu'une fois.
3. Il revérifie l'expiration et le consentement, puis appelle le fournisseur. Un code expiré n'est jamais envoyé.
4. Le retour du fournisseur met l'état à jour : `pending → sending → accepted → delivered | failed | expired`.

### Doublon ou perte
Si le fournisseur ne répond pas, on ignore si le message est parti.

| Classe | Règle en cas de doute |
|---|---|
| Critique et transactionnelle | On renvoie. Un doublon est tolérable, et le code reste le même. |
| Campagne | On ne renvoie pas. Un message perdu gêne moins qu'une promotion reçue deux fois. |

Les erreurs passagères (429, 5xx) sont réessayées avec un délai croissant et aléatoire, jusqu'à expiration. Les erreurs définitives ne le sont jamais.

### Campagnes
- L'identifiant d'envoi est calculé à partir de campagne + utilisateur + canal + appareil. Une clé Redis à durée limitée écarte les doublons quand un lot est rejoué. Si Redis perd ses données, quelques doublons sont possibles, et seulement sur les campagnes.
- Les préférences sont lues par lot de 1 000, soit environ 6 requêtes par seconde : aucun cache n'est nécessaire.
- L'expanseur ne garde que 2 minutes d'avance en file, donc une annulation prend effet rapidement.
- Le débit monte par paliers, avec un premier envoi à 1 % de l'audience.

## 4. Données principales

| Table | Contenu | Point clé |
|---|---|---|
| `notification_type` | classe, canaux, durée de validité, services autorisés | modifiée par revue |
| `template` | canal, langue, version | versions immuables |
| `device` | utilisateur, plateforme, jeton, dernière activité | jeton unique, environ 15 M de lignes |
| `contact_point` | email ou téléphone, vérifié, bloqué | rejets et plaintes bloquent l'adresse |
| `preference` | utilisateur, catégorie, canal | clé composée des trois |
| `consent_event` | qui, quoi, quand, source | ajout seul, sert de preuve |
| `notification` | type, utilisateur, expiration | unicité (service, clé d'idempotence) dans une table non partitionnée, purgée à 7 jours |
| `delivery` | canal, état, tentatives, bail, identifiant fournisseur | partitionnée par jour |
| `campaign` | audience, état, débit, approbateur | pause et annulation |

## 5. Particularités par canal

**Push**
- Un jeton signalé invalide (`410` chez APNs, `UNREGISTERED` chez FCM) est supprimé aussitôt.
- « Accepté » ne veut pas dire « reçu ». Pour une alerte critique, l'application accuse réception ; sans réponse sous 60 s, un SMS part. Pour un code de connexion, l'utilisateur choisit le canal.
- Le quota FCM par défaut est, de mémoire, de 600 000 messages par minute. J'en réserve 20 % au transactionnel.

**Email**
- Sous-domaines distincts pour le transactionnel et le marketing, afin qu'une campagne mal reçue ne bloque pas les réinitialisations de mot de passe.
- SPF, DKIM, DMARC et désinscription en un clic sont obligatoires pour les gros expéditeurs chez Gmail et Yahoo. Arrêt automatique de la campagne si les plaintes dépassent 0,1 %.
- **Prévoyez 4 à 8 semaines de montée en charge** avant d'écrire à 10 millions d'adresses.

**SMS**
- Un seul caractère hors alphabet GSM, comme « ê » ou une émoji, fait passer la limite de 160 à 70 caractères et peut doubler la facture. Les modèles sont contrôlés avant publication.
- Un SMS à toute la base coûterait environ 500 000 €. Les campagnes SMS sont donc désactivées par défaut, avec un budget journalier bloquant.
- Deux fournisseurs actifs, 90 % / 10 %, pour que le secours soit réellement éprouvé.

## 6. Sécurité et vie privée

| Risque | Parade |
|---|---|
| Un service compromis envoie de l'hameçonnage à toute la base | Identité par service, liste de types autorisés, quota par service, modèles imposés |
| Campagne envoyée par erreur ou malveillance | Double validation au-delà de 10 000 destinataires, MFA, journal d'audit, arrêt d'urgence |
| Fraude aux SMS surtaxés via les demandes de code | Limites par numéro, IP, compte et préfixe ; pays autorisés explicitement ; alerte sur le taux de codes réellement saisis |
| Faux retours de fournisseurs | Signature et horodatage vérifiés, traitement idempotent |
| Fuite de données | Codes chiffrés puis effacés après envoi, aucun contenu ni numéro dans les journaux, rien de sensible dans les push (écran verrouillé, transit par Apple et Google) |
| Injection dans les modèles | Échappement systématique, liens limités à vos domaines |

**RGPD :** consentement distinct par canal pour le marketing, désinscription immédiate, suppression propagée aux fournisseurs, contrats de sous-traitance. Je propose 30 jours pour le détail des envois et 13 mois pour les statistiques pseudonymisées, à valider avec votre juriste, comme les horaires légaux de prospection par pays.

## 7. Pannes prévues

| Panne | Comportement |
|---|---|
| Fournisseur SMS en panne | Coupe-circuit, bascule sur le second |
| Fournisseur email en panne | Mise en attente ; les codes proposent le SMS. Un second fournisseur n'est utile que s'il reçoit du trafic régulier |
| FCM ou APNs ralenti | Seule la file concernée grossit, les campagnes sont suspendues |
| PostgreSQL bascule de zone | L'API répond 503 pendant la bascule, l'appelant réessaie avec la même clé |
| ClickHouse indisponible | Les envois continuent, les événements attendent en file |
| Message toujours en échec | File d'erreurs, alerte, rejeu manuel |
| Perte de la région | Service interrompu : risque accepté dans cette version |

**Alertes principales :** âge du plus ancien message par file (critique > 5 s), taux d'échec par fournisseur et par pays, taux de codes saisis, plaintes email, dépense SMS horaire.

## 8. Coût mensuel indicatif

| Poste | Calcul | Ordre de grandeur |
|---|---|---|
| SMS | 6 M × 0,05 € | **300 000 €** |
| Email | 150 M × 0,10 $/1 000 | 15 000 $ |
| Push | pas de frais par message | 0 |
| Infrastructure | non chiffrée | à estimer une fois le cloud choisi |

Le levier le plus rentable est de **remplacer une partie des codes SMS** par une application d'authentification, une clé d'accès ou un push : 50 % de moins économise environ 150 000 € par mois.

## 9. Ordre de réalisation

1. **Socle :** API, préférences, push et email transactionnels. *Validé si* aucun envoi n'est perdu quand on arrête brutalement un worker.
2. **SMS et codes :** deux fournisseurs, protections antifraude. *Validé si* la bascule se fait sans intervention.
3. **Campagnes :** expanseur, double validation, montée en charge email dès le début de cette étape. *Validé si* le p95 critique reste sous 2 s pendant une campagne simulée de 15 M de push.
4. **Optimisation :** choix du meilleur canal, regroupement des messages, tests A/B.

## 10. Ce que j'ai besoin de savoir

1. **Quels volumes réels, et quel délai pour toucher toute la base ?** Passer de 30 à 5 minutes demanderait environ 50 000 push/s, donc un quota FCM négocié et une étude à part.
2. **Le SMS sert-il au marketing ?** Cela change le budget et les obligations légales.
3. **Quels pays ?** Le prix du SMS, les règles d'expéditeur et la localisation des données en dépendent.
4. **Quel cloud et quelle équipe d'exploitation ?** C'est ce qui pourrait faire changer SQS ou ClickHouse.

**Limites :** c'est une conception sur papier, sans test de charge. Les tarifs et quotas des fournisseurs sont cités de mémoire et doivent être vérifiés avant tout engagement.

Les réponses 1 et 2 sont les plus déterminantes. Avec elles, je peux passer au schéma SQL et au contrat OpenAPI de l'étape 1.
