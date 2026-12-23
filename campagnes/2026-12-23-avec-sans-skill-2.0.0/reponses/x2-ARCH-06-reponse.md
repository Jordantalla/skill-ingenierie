# Système de notifications push, email et SMS pour 10 millions d'utilisateurs

**Ma recommandation :** une seule application modulaire, déployée en plusieurs rôles (API, planificateur, workers par canal), avec PostgreSQL et une file de messages managée. Ni microservices ni Kafka au départ : les volumes ne le justifient pas.

Trois problèmes dominent la conception :

1. **Un code de connexion ne doit jamais attendre derrière une campagne de 10 millions de messages.** D'où des files et des quotas séparés par priorité.
2. **Le débit est surtout limité par les fournisseurs** (quotas, réputation email), pas par vos serveurs.
3. **Le SMS domine le coût** et attire la fraude. Il est réservé aux messages critiques et plafonné.

Tout ceci est une conception sur papier : rien n'est implémenté ni testé en charge. Les volumes sont mes hypothèses.

## 1. Cadrage

**Niveau visé : production**, car le système porte des codes de connexion et des données personnelles à grande échelle. Cela impose un modèle de menace, des tests en CI, de l'observabilité, un retour arrière et une restauration testée.

| Exigence | Critère d'acceptation provisoire |
|---|---|
| Message critique (code, alerte de sécurité) | 99 % remis au fournisseur en moins de 5 s, **même pendant une campagne** |
| Campagne push | 10 M d'utilisateurs en 30 min ; arrêt effectif en moins de 10 s |
| Préférences | aucun message marketing remis au fournisseur après prise en compte d'un désabonnement |
| Doublons | la même demande envoyée deux fois crée une seule notification |
| Disponibilité de l'API | 99,9 % par mois, soit environ 43 min d'arrêt |
| Reprise | perte d'une zone : aucune demande acceptée perdue, retour en moins de 15 min |

**Hors périmètre :** boîte de réception dans l'application, WhatsApp, éditeur visuel d'emails, ciblage par IA.

## 2. Estimation

Hypothèses : 1,5 appareil par utilisateur ; 15 M de notifications transactionnelles par jour (12 M push, 2,9 M email, 0,1 M SMS) ; une campagne push générale tous les deux jours ; une campagne email générale par semaine, étalée sur 4 h ; pointe transactionnelle à 10 fois la moyenne.

| Canal | Envois/jour | Pointe transactionnelle | Pointe campagne | Total en pointe |
|---|---|---|---|---|
| Push | 25,5 M | 2 100/s | 8 300/s | **10 400/s** |
| Email | 4,3 M | 340/s | 690/s | **1 030/s** |
| SMS | 0,1 M | 12/s | aucune | **12/s** |

- **Moyenne :** 30 M d'envois/jour, soit environ 350/s. La pointe est 33 fois supérieure : c'est elle qui justifie une file.
- **Appels push simultanés :** 10 400/s × 150 ms ≈ 1 600, soit quelques workers asynchrones.
- **Stockage :** environ 20 Go/jour, 30 avec les index. Sur 30 jours : 900 Go, ou 1,8 To avec une réplique.
- **Bande passante :** push ≈ 21 Mo/s (2 Ko par message), email ≈ 77 Mo/s (75 Ko par message).
- **Effet sur votre propre backend :** si 5 % des destinataires ouvrent l'application pendant ces 30 min, à 10 requêtes chacun, comptez environ 2 800 requêtes/s de plus. **Le débit d'une campagne doit aussi respecter la capacité du reste du produit.**

## 3. Architecture

```mermaid
flowchart LR
  P[Services producteurs] -->|identité de service| API
  A[Console campagnes] -->|SSO + MFA| API
  U[App / web] -->|session utilisateur| API
  subgraph APP["Zone application : un code, plusieurs rôles"]
    API[API]
    R[Relais outbox]
    C[Planificateur de campagnes]
    WX[Workers critiques]
    WN[Workers normaux et campagnes]
    H[Réception des webhooks]
  end
  subgraph DATA["Zone données : aucun accès Internet"]
    DB[(PostgreSQL + secours)]
    Q[[Files par canal et priorité + files d'erreurs]]
    RL[(Redis : quotas)]
    S[(Stockage objet : événements)]
  end
  API --> DB
  DB --> R --> Q
  DB --> C --> Q
  Q --> WX & WN
  WX & WN --> DB
  WX & WN --> RL
  WX & WN --> EXT[APNs, FCM, 2 fournisseurs email, 2 fournisseurs SMS]
  EXT -->|accusés signés| H --> Q
  WN --> S
```

**Files :** `critique`, `transactionnel` et `campagne` pour chaque canal, plus une file pour les accusés. Les messages critiques ont leurs propres workers et une part réservée du quota fournisseur, par exemple 20 %.

### Parcours d'un message transactionnel

1. Le producteur appelle l'API avec une clé d'idempotence.
2. L'API enregistre la notification **et** l'événement à publier dans la même transaction, puis répond `202`.
3. Le relais publie dans la bonne file.
4. Le worker vérifie l'expiration, les préférences, les heures calmes et les plafonds **au moment de l'envoi**.
5. Il réserve l'envoi en base, appelle le fournisseur, puis enregistre le résultat.
6. L'accusé éventuel arrive par webhook et met à jour le statut, sans jamais le faire reculer.

### Parcours d'une campagne

1. Une personne crée la campagne et **une autre l'approuve**.
2. Un envoi test part vers 1 % de l'audience. La suite est bloquée si les erreurs ou les plaintes dépassent un seuil.
3. Le planificateur parcourt l'audience par lots de 500 et enregistre sa position. Une campagne de 10 M représente donc 20 000 messages de file, pas 10 millions.
4. Chaque worker relit l'état de la campagne avant chaque lot et au plus toutes les 5 s, pour permettre l'arrêt d'urgence.

### Lecture d'un statut

`GET /v1/notifications/{id}` lit la base et ne renvoie que les notifications du producteur appelant.

## 4. API et données

| Point d'entrée | Rôle |
|---|---|
| `POST /v1/notifications` | envoi transactionnel : destinataire, modèle, variables, expiration |
| `GET /v1/notifications/{id}` | statut par canal |
| `PUT /v1/me/devices/{id}` | enregistrer ou renouveler un jeton push |
| `GET` et `PATCH /v1/me/preferences` | choix par catégorie et par canal |
| `POST /v1/campaigns`, puis `/approve`, `/pause`, `/cancel` | cycle de vie d'une campagne |
| `POST /v1/webhooks/{fournisseur}` | accusés, rebonds, plaintes, STOP |
| `POST /v1/unsubscribe/{jeton}` | désabonnement en un clic, sans connexion |

La priorité est **fixée par le modèle de message**, pas par l'appelant. Sinon, tout finit par devenir critique.

| Table | Clé | Accès principal |
|---|---|---|
| `contact` | `user_id` | email, téléphone, langue, fuseau |
| `device` | `(user_id, device_id)` ; jeton unique | appareils d'un lot d'utilisateurs |
| `preference` | `(user_id, category, channel)` | droits d'un lot d'utilisateurs |
| `suppression` | `(channel, hash de l'adresse)` | rebonds, plaintes, STOP |
| `idempotency` | `(producer_id, key)` | dédoublonnage à l'entrée, conservé 48 h |
| `notification` | `(day, id)` | statut ; partition par jour |
| `delivery` | `(day, notification_id ou campaign_id, recipient_id, channel, endpoint_id)` | réservation et résultat ; partition par jour |
| `campaign`, `campaign_batch` | `id` / `(campaign_id, n)` | avancement et reprise |
| `outbox` | `id` | événements à publier |

Deux points à ne pas manquer :

- `idempotency` est séparée, car PostgreSQL ne garantit pas l'unicité globale d'une clé sur une table partitionnée par jour.
- `day` est fixé à la création et transporté dans le message. Une nouvelle tentative après minuit retombe ainsi sur la même ligne.

**Pas de cache pour les préférences :** par lots de 500, la campagne push ne demande qu'environ 11 lots/s.

## 5. Garanties d'envoi

| Opération | Garantie |
|---|---|
| Création d'une notification | forte : contrainte unique et transaction |
| Désabonnement | forte : lecture sur la base primaire à l'envoi |
| Traitement des files | au moins une fois, avec réservation unique par destinataire |
| Statuts et statistiques | à terme |

**L'envoi « exactement une fois » est impossible.** Si un worker tombe après l'appel au fournisseur mais avant d'enregistrer la réponse, on ignore si le message est parti. L'envoi passe alors en `incertain` :

- **Push :** renvoyer avec le même identifiant ; l'application élimine le doublon quand elle en a la main.
- **Code ou alerte :** renvoyer si le message n'a pas expiré. Un doublon vaut mieux qu'un blocage.
- **Marketing :** ne pas renvoyer.
- **Email et SMS :** transmettre une clé d'idempotence si le fournisseur en propose une.

**Nouvelles tentatives :** seulement sur les erreurs temporaires, espacées, avec aléa et jamais après expiration. Un jeton invalide est supprimé ; un rebond définitif bloque l'adresse.

**Secours push → SMS :** l'acceptation par APNs ou FCM ne prouve pas l'affichage. Pour les alertes critiques, l'application envoie un accusé ; sans lui après 60 s, le SMS part. Pour un code de connexion, envoyez directement sur le canal choisi.

## 6. Pannes et limites

| Panne | Effet | Détection | Réaction | Perte |
|---|---|---|---|---|
| Fournisseur SMS ou email **lent** | retard | latence p99 | délai court, disjoncteur, second fournisseur | aucune, doublon possible |
| APNs ou FCM indisponible | push retardés | taux d'erreur | attente jusqu'à expiration, SMS si critique | messages expirés |
| File indisponible | envois retardés | âge de l'outbox | l'API accepte toujours, l'outbox se vide ensuite | aucune |
| Base primaire perdue | API et envois suspendus | contrôle de santé | bascule sur le secours synchrone | aucune attendue |
| Redis perdu | régulation moins précise | erreurs de connexion | quota local prudent par worker | compteurs seulement |
| Campagne défectueuse | mauvais message diffusé | erreurs, plaintes | arrêt d'urgence | les messages partis sont irrécupérables |
| Suppression accidentelle | données fausses, y compris sur le secours | audit | restauration à un instant donné | selon la sauvegarde |

- **Premier goulot externe :** les quotas push par projet et la montée en réputation des domaines email. Confirmez que 10 400 push/s sont autorisés ; **une première campagne de 10 M d'emails depuis un domaine neuf serait probablement bloquée**. Prévoyez une montée progressive sur plusieurs semaines et des sous-domaines distincts pour le transactionnel et le marketing.
- **Premier goulot interne :** les écritures de `delivery`, environ 23 000 lignes/s en pointe (réservation puis résultat). Elles sont groupées par lots ; c'est le premier test de charge à faire.
- **Points uniques restants :** la région cloud, APNs pour iOS et la base primaire pendant sa bascule.

**Alertes prioritaires :** âge du plus vieux message critique (> 5 s), messages en file d'erreurs, taux d'échec par fournisseur et pays, dépense SMS horaire, taux de plaintes email.

## 7. Sécurité et vie privée

| Entrée | Anonyme | Utilisateur | Producteur | Marketing | Approbateur |
|---|---|---|---|---|---|
| Envoyer une notification | non | non | ses modèles autorisés | non | non |
| Lire un statut | non | non | les siens | non | non |
| Appareils et préférences | non | les siens | non | non | non |
| Créer une campagne | non | non | non | oui | oui |
| Approuver une campagne | non | non | non | non | oui, **sauf la sienne** |
| Suspendre ou annuler une campagne | non | non | non | les siennes | oui |
| Webhook | signature valide obligatoire | non | non | non | non |
| Désabonnement | jeton signé, limité à cette action | idem | non | non | non |

| Menace | Contrôle | Test attendu |
|---|---|---|
| Fraude aux SMS vers des numéros surtaxés | pays autorisés, limites par compte, numéro et IP, plafond de dépense | dépasser chaque limite : aucun SMS envoyé |
| Producteur compromis qui envoie du phishing | modèles approuvés, domaines de liens autorisés, quota par service | modèle non autorisé → 403 |
| Faux accusés ou rejeu | signature du corps brut, horodatage borné, traitement idempotent | signature fausse ou rejouée → aucun effet |
| Lecture des données d'autrui | contrôle du propriétaire sur chaque objet | autre utilisateur ou producteur → 404 |
| Jeton push resté lié à un ancien compte | dissociation à la déconnexion, jeton unique | changement de compte → aucun push de l'ancien |
| Fuite d'un code de connexion | expiration courte, variables chiffrées puis effacées, jamais dans les logs | recherche du code dans logs et base → absent |
| Campagne malveillante ou erronée | double validation, MFA, envoi test, audit externe au service | auto-approbation → 403 |

Le contenu push peut s'afficher sur un écran verrouillé : n'y mettez aucune donnée sensible. Les clés fournisseurs restent dans un gestionnaire de secrets.

**Conformité, si vos utilisateurs sont dans l'UE (à valider par votre DPO) :**

- Séparer les messages de service du marketing. Ce dernier demande en principe un consentement préalable par email et SMS, avec quelques exceptions.
- Conserver la preuve du consentement et proposer un retrait simple : désabonnement en un clic et STOP.
- Conserver le détail des envois 30 jours, puis seulement des agrégats. Cette durée est à confirmer.
- Encadrer les fournisseurs par contrat, vérifier les transferts hors UE et évaluer la nécessité d'une analyse d'impact.
- Propager l'effacement d'un compte aux jetons, événements et fournisseurs.

## 8. Choix structurants

| Décision | Retenu | Écarté, et pourquoi |
|---|---|---|
| Structure | application modulaire, rôles déployés séparément | microservices : coût d'exploitation sans besoin démontré |
| File | file de tâches managée | Kafka : utile pour le rejeu et de nombreux consommateurs, mais les nouvelles tentatives différées par message y sont plus lourdes |
| Base | PostgreSQL partitionné | base NoSQL distribuée : à envisager si le test d'écriture échoue |
| Langage | **Java/Kotlin + Spring Boot** : transactions, SDK et outillage matures | **Go** : très bon pour les workers et plus léger, mais davantage à assembler. À préférer si votre équipe le maîtrise |
| Campagne push | envoi par appareil | diffusion par « topic » : plus simple, mais sans contrôle fin des préférences ni suivi individuel |
| Hébergement | une région, plusieurs zones | multirégion : seulement si la réglementation ou la reprise l'exige |

**Construire ou acheter ?** APNs, FCM et l'acheminement email/SMS restent externes dans tous les cas. Une plateforme d'engagement du marché est préférable si votre besoin est surtout marketing ou si vous n'avez pas d'équipe pour l'astreinte. Construire se justifie par le contrôle des données, l'intégration ou le coût à ce volume. Demandez un devis avant de trancher.

### Coût dominant

Avec un prix **fictif** de 0,05 € par SMS, 100 000 SMS/jour coûtent **150 000 €/mois**, et une campagne SMS vers toute la base **500 000 €**. Remplacez ce prix par vos devis par pays. Le premier levier d'économie est de proposer une passkey ou une application d'authentification à la place des codes SMS.

### Quand faire évoluer l'architecture

| Signal mesuré | Évolution |
|---|---|
| Écritures > 70 % de la capacité testée, après optimisation | base dédiée à `delivery`, puis répartition par destinataire |
| Au moins 3 équipes consomment les événements, ou besoin de rejeu | journal de type Kafka |
| Requêtes statistiques qui ralentissent les envois | base analytique alimentée par le stockage objet |
| Plusieurs équipes bloquées par un déploiement commun | extraction d'un canal en service |

## 9. Ordre de réalisation

1. **Tranche critique :** API, outbox, un fournisseur SMS et un email, préférences, limites antifraude.
2. **Push :** appareils, APNs/FCM, nettoyage des jetons, accusé de l'application.
3. **Résilience :** seconds fournisseurs, disjoncteurs, alertes, restauration testée.
4. **Campagnes :** lots, approbation, arrêt d'urgence, montée progressive de 1 % à 100 %.

**Test décisif avant les campagnes :** avec de faux fournisseurs, envoyer 15 M de push en 30 min tout en injectant la pointe transactionnelle. Tuer des workers et ralentir un fournisseur pendant l'essai. Le délai critique doit rester sous 5 s, sans notification perdue.

## 10. Questions qui peuvent changer la conception

1. **Quelle est la part de marketing et de transactionnel ?** Elle décide surtout entre construire et acheter.
2. **Faut-il vraiment toucher 10 M de personnes en 30 min ?** En 2 h, la pointe des campagnes push passe de 8 300/s à environ 2 100/s.
3. **Dans quels pays envoyez-vous, et avec quel budget SMS ?** Cela détermine les fournisseurs, le coût et les règles applicables.
4. **Quels cloud, langage et taille d'équipe avez-vous ?** Cela peut inverser le choix Java/Go et celui de la file.
5. **Les messages portent-ils des données de santé ou bancaires ?** Si oui, le niveau d'exigence, l'hébergement et la conformité sont à revoir.

Commencez par les questions 1 et 3 : ce sont elles qui pèsent le plus sur le budget. Avec vos réponses, l'étape suivante est de remplacer mes volumes, puis de détailler la tranche critique.
