# Système de notifications push, email et SMS pour 10 M d'utilisateurs

**Ma recommandation :** construire l'orchestration (préférences, priorités, reprises, suivi) et acheter la livraison (APNs/FCM, un service d'email, deux agrégateurs SMS). Une API, des files séparées par canal et par priorité, et des workers suffisent : ni Kafka ni dizaine de microservices au départ.

Trois contraintes façonnent la conception :

- **Les pics.** La moyenne est faible (environ 400 envois/s), mais une campagne monte à 12 000/s.
- **Le coût des SMS.** Il écrase tous les autres.
- **L'isolation.** Une campagne ne doit jamais retarder un code de connexion.

## 1. Hypothèses et dimensionnement

Vous n'avez pas donné de volumes : ceux-ci sont mes hypothèses, à corriger.

| Canal | Hypothèse | Volume/jour | Pic visé |
|---|---|---|---|
| Push | 3 par utilisateur et par jour | 30 M | 12 000/s (campagne) |
| Email | 0,5 par utilisateur et par jour | 5 M | 700/s (10 M en 4 h) |
| SMS | 2 % des utilisateurs par jour | 200 000 | 50/s |

**Campagne push à toute la base :** avec 1,5 appareil par utilisateur, elle représente 15 M d'envois, dont 9 M sur Android si la part est de 60 %. Le quota FCM par défaut est, de mémoire, de 600 000 messages/min, soit 10 000/s. En plafonnant les campagnes à 7 000/s pour réserver le reste aux messages urgents, il faut environ 21 minutes. Viser 5 minutes demanderait une hausse de quota.

**Coût mensuel, ordre de grandeur avec des tarifs à confirmer :**

- SMS : 6 M × 0,05 € ≈ **300 000 €**
- Email : 150 M × 0,10 € les 1 000 ≈ 15 000 €
- Push : pas de coût à l'envoi

Réservez donc le SMS aux codes de connexion et aux alertes critiques. Un seul SMS à toute la base coûterait environ 500 000 €.

**Objectifs de service proposés :**

- Message critique remis au fournisseur en moins de 5 s (p99)
- Campagne push terminée en moins de 30 min
- API disponible à 99,95 %
- Aucune notification acceptée n'est perdue

## 2. Architecture

```
Services métier              Back-office campagnes
      |                              |
      v                              v
API de notification          Planificateur : découpe
(auth, idempotence)          en lots de 500 utilisateurs
      |                              |
      v                              |
PostgreSQL (+ outbox)                |
      |                              |
      v                              v
  Files par canal ET priorité (+ file d'échecs pour chacune)
  critique | transactionnel | campagne
      |
      v
  Workers push / email / SMS
  préférences -> modèle -> débit -> envoi
      |
      v
  APNs, FCM | service email | SMS A, SMS B
      |
      v
  Webhooks signés -> file -> statuts, désinscriptions, analytique
```

| Besoin | Choix | Alternative écartée, et quand y revenir |
|---|---|---|
| Files | File managée (type SQS) | Kafka : utile si plusieurs équipes doivent relire le flux |
| Données de référence | PostgreSQL avec réplicas | Cassandra/DynamoDB : seulement si les écritures saturent PostgreSQL |
| Débit, plafonds par utilisateur | Redis | Compteurs SQL : trop de contention en campagne |
| Événements de livraison | Stockage objet + base colonnaire | PostgreSQL : environ 100 M de lignes/jour |

**Données principales :**

- `device` : jeton, plateforme, dernière activité (environ 15 M de lignes)
- `preference` : uniquement les écarts à la valeur par défaut, par canal et catégorie
- `consent` : historique horodaté, jamais écrasé
- `notification` : partitionnée par jour, 30 jours en ligne (environ 180 Go hors index pour 12 M/jour hors campagnes)
- `idempotency_key` : table séparée, car une contrainte d'unicité sur une table partitionnée doit inclure la clé de partition
- `campaign`, `campaign_batch` : avancement et reprise par lot

## 3. Parcours d'un message

```
POST /v1/notifications
Idempotency-Key: commande-8841-expediee
{ "user_id": "...", "type": "order_shipped", "data": {...}, "expires_at": "..." }
-> 202 { "id": "..." }
```

1. Le service appelant donne un **type**, pas un canal. Un catalogue central fixe pour chaque type la priorité, les canaux, le modèle et la durée de vie. Un service ne peut donc pas se déclarer « critique » lui-même.
2. La notification et son entrée d'outbox sont écrites dans la même transaction, puis publiées. Un balayage republie ce qui serait resté bloqué.
3. Le worker vérifie expiration, préférences, heures calmes et plafond **au moment de l'envoi** : une désinscription faite entre-temps est respectée.
4. Il envoie, puis enregistre le résultat. Les webhooks complètent le statut, sans jamais le faire régresser s'ils arrivent dans le désordre.

**Stratégie par type :**

| Type | Canaux | Heures calmes |
|---|---|---|
| Code de connexion | SMS, bascule sur le 2ᵉ agrégateur | Ignorées |
| Alerte de sécurité | Push et email en parallèle | Ignorées |
| Suivi de commande | Push, sinon email | Respectées |
| Marketing | Push ou email, avec consentement | Respectées |

Une réponse positive d'APNs ou de FCM signifie « accepté », pas « affiché ». Une bascule « push non reçu, donc SMS » exige un accusé envoyé par l'application, qui reste lui-même imparfait.

## 4. Quand ça casse

| Panne | Comportement |
|---|---|
| Fournisseur lent ou en erreur | Nouvelles tentatives espacées avec aléa, puis coupe-circuit. Le SMS critique bascule sur B |
| Erreur définitive (jeton invalide, adresse inexistante) | Pas de nouvelle tentative, jeton ou adresse désactivé |
| Worker arrêté en plein envoi | Le message est repris, avec un **doublon possible** |
| Redis indisponible | Débit fixe prudent par worker, campagnes en pause, critiques maintenus |
| PostgreSQL indisponible | L'API refuse (503) plutôt que d'accepter puis perdre ; bascule sur le réplica |
| Campagne erronée | Arrêt d'urgence vérifié tous les 50 envois |

La livraison « exactement une fois » est impossible avec ces fournisseurs. On garantit « au moins une fois », et on limite les doublons par l'idempotence, les points de reprise et les identifiants de regroupement push. Pour un code de connexion, on renvoie toujours le même code.

## 5. Sécurité, conformité et délivrabilité

- **Fraude au SMS surtaxé :** risque financier direct. Liste de pays autorisés, limites par numéro, IP et compte, plafond de dépense quotidien avec alerte.
- **Accès :** chaque service appelant est authentifié et limité à ses propres types. Une campagne au-delà de 100 000 destinataires exige une seconde validation.
- **Données :** pas de contenu sensible dans les push, visibles écran verrouillé. Codes chiffrés dans les files, jamais journalisés. Numéros et emails masqués dans les logs.
- **Webhooks :** signature vérifiée, rejeu bloqué.
- **RGPD :** consentement marketing prouvable, suppression propagée aux fournisseurs, contrats de sous-traitance. Les horaires et mentions du SMS commercial varient selon le pays : à valider avec un juriste.
- **Email :** sous-domaines distincts pour transactionnel et marketing, SPF/DKIM/DMARC, désinscription en un clic, montée en charge progressive. Envoyer 10 M d'emails dès le premier jour ruinerait votre réputation d'expéditeur.

## 6. Exploitation et mise en route

**Alertes à poser d'abord :** âge du plus vieux message critique en file, taux d'échec par fournisseur, délai p99, dépense SMS par heure, taux de plaintes email. L'âge du message compte plus que la taille de la file.

**Ordre de construction :**

1. API, catalogue, préférences et push/email transactionnels. *Validé si* un worker tué en charge ne perd aucun message.
2. SMS avec deux agrégateurs et protection antifraude. *Validé si* la coupure de A bascule sur B dans le délai de validité du code.
3. Campagnes, arrêt d'urgence et limitation de débit. *Validé si* le p99 critique reste sous 5 s pendant une campagne simulée de 15 M d'envois.
4. Analytique, regroupement en résumés, puis seconde région si l'objectif de disponibilité l'exige.

Les tests de charge se font contre de faux fournisseurs qui simulent lenteurs et erreurs. Ils fixeront aussi le nombre de workers. À 100 ms par envoi, 12 000/s représentent environ 1 200 requêtes simultanées, ce qui reste modeste.

## 7. Ce que j'ai besoin de savoir

Par ordre d'impact :

1. **À quoi servira le SMS, et dans quels pays ?** Je suppose codes et alertes seulement. Du marketing par SMS changerait le budget d'un ordre de grandeur.
2. **Une campagne doit-elle toucher tout le monde en 30 minutes, ou en 5 ?** Je suppose 30.
3. **Avez-vous une équipe pour l'exploiter, et un cloud imposé ?** Je suppose que oui pour l'équipe, et un cloud managé en région UE. Sans équipe dédiée, une plateforme du marché (Braze, OneSignal, etc.) est probablement un meilleur choix, au moins pour les campagnes.

Les quotas et tarifs cités viennent de ma connaissance générale et n'ont pas été vérifiés : confirmez-les auprès des fournisseurs avant de budgéter.

Avec vos réponses, je peux détailler le schéma SQL et le contrat OpenAPI, ou démarrer l'étape 1.
