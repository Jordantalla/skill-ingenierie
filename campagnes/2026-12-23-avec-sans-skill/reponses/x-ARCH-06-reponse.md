# Système de notifications push, email et SMS pour 10 M d'utilisateurs

**L'essentiel**
- Le débit moyen est modeste, environ 350 envois/s. La difficulté vient des **campagnes** (9 M de push en 30 min), des **quotas des fournisseurs** et du **coût des SMS**.
- Je recommande un **service modulaire unique** (une API et des workers), avec **PostgreSQL** et des **files managées séparées par priorité et par canal**. Ni Kafka, ni sharding, ni microservices au départ.
- Règle centrale : un code de connexion ne doit jamais attendre derrière une campagne marketing.
- Le SMS représente probablement plus de 90 % de la facture. C'est la première hypothèse à vérifier.

Ceci est une conception sur hypothèses : rien n'a été implémenté ni testé en charge.

## 1. Cadrage

**Besoin** : permettre aux équipes et services internes d'envoyer des notifications transactionnelles et marketing, en respectant les préférences de chacun, sans doublon notable ni perte silencieuse.

**Niveau visé** : production. Cela implique un modèle de menace, des tests en CI, de l'observabilité, un rollback et une restauration testée. En banque, en santé ou dans un autre secteur régulé, il faudrait ajouter un PRA testé, une revue de sécurité indépendante et une gestion formelle des changements.

**Hors périmètre** : éditeur visuel de campagnes, segmentation avancée, boîte de réception dans l'application, messagerie entre utilisateurs.

| Exigence | Critère d'acceptation (cible proposée) |
|---|---|
| Codes et alertes de sécurité rapides | p95 < 5 s entre l'appel API et l'acceptation par le fournisseur, **même pendant une campagne** |
| Autres messages transactionnels | p95 < 30 s |
| Campagne push | 9 M d'appareils en 30 min, avec pause et arrêt effectifs en moins de 1 min |
| Pas de double demande | Deux appels avec la même clé d'idempotence créent une seule notification |
| Désinscription | Aucun envoi marketing dont la vérification a lieu après l'enregistrement du refus |
| Pas de perte silencieuse | Toute demande acceptée finit dans un état final : envoyée, échouée, expirée ou supprimée |
| Disponibilité de l'API | 99,95 % par mois |
| Reprise | Perte d'une zone : RPO ≈ 0, RTO 5 min. Perte de région : RPO 5 min, RTO 4 h |

« Accepté par le fournisseur » ne veut pas dire « reçu » : la remise finale dépend des opérateurs, d'Apple et de Google.

## 2. Estimation de charge

Hypothèses : 60 % des utilisateurs acceptent le push, 1,5 appareil chacun, 3 push/jour ; 0,3 email/jour par utilisateur ; 2 % des utilisateurs reçoivent un SMS chaque jour.

| Flux | Calcul | Résultat |
|---|---|---|
| Push quotidiens | 6 M × 3 × 1,5 appareil | 27 M envois/jour |
| Emails quotidiens | 10 M × 0,3 | 3 M/jour |
| SMS quotidiens | 10 M × 2 % | 200 000/jour (2,3/s, ≈ 25/s en pic ×10) |
| **Moyenne** | 30,2 M ÷ 86 400 | **≈ 350 envois/s** |
| Demandes à l'API | 21,2 M/jour, pic ×5 | 245/s, **≈ 1 250/s en pic** |
| **Campagne push** | 9 M ÷ 30 min | **5 000/s** |
| Campagne email | 8 M ÷ 4 h | ≈ 560/s |
| Appels simultanés en campagne | 5 000/s × 0,2 s | ≈ 1 000, soit quelques workers en HTTP/2 |
| Stockage transactionnel | ≈ 20 Go/jour × 30 jours, + 50 % d'index | ≈ 0,9 To, avant réplica |

**Pourquoi 30 minutes et pas 15 ?** En 15 min, il faudrait 600 000 messages/min. C'est, de mémoire, le quota par défaut de FCM pour un projet : il n'y aurait aucune marge. À confirmer dans la console Google. Étaler protège aussi votre propre backend : 5 % d'ouvertures représentent 300 000 personnes qui arrivent dans l'application.

## 3. Architecture

```mermaid
flowchart LR
  subgraph Internes["Zone interne"]
    S[Services métier]
    A[Console campagnes<br/>SSO + MFA]
  end
  subgraph Plateforme["Plateforme de notifications"]
    API[API<br/>authN, authZ, idempotence]
    DB[(PostgreSQL<br/>multi-zone)]
    R[Relais outbox]
    P[Planificateur<br/>de campagnes]
    Q1[[Files critiques<br/>par canal]]
    Q2[[Files standard<br/>par canal]]
    Q3[[Files marketing<br/>par canal]]
    W[Workers d'envoi<br/>pools séparés]
    RD[(Redis<br/>débit, anti-doublon campagne)]
    WH[Récepteur de webhooks]
    E[[File d'événements]]
    AN[(Stockage objet<br/>+ base analytique)]
  end
  subgraph Tiers["Fournisseurs externes"]
    PU[APNs / FCM]
    EM[Email A / B]
    SM[SMS A / B]
  end
  S --> API
  A --> API
  API --> DB
  DB --> R
  R --> Q1 & Q2
  DB --> P --> Q3
  Q1 & Q2 & Q3 --> W
  W <--> DB
  W <--> RD
  W --> PU & EM & SM
  EM & SM -->|statuts, plaintes| WH --> E
  W --> E
  E --> DB
  E --> AN
```

Les trois sous-graphes sont les frontières de confiance. API et workers partagent le même code, mais se déploient et se dimensionnent séparément.

### Parcours d'un message transactionnel
1. Le service appelle l'API avec une clé d'idempotence.
2. Dans **une seule transaction**, l'API enregistre la clé, la notification et une ligne d'outbox, puis répond `202`. Une panne de file ne perd donc rien.
3. Le relais publie vers la file correspondant à la priorité et au canal.
4. Le worker vérifie **au moment de l'envoi** l'expiration, les préférences et la liste d'exclusion, puis réserve l'envoi par une mise à jour conditionnelle.
5. Il appelle le fournisseur (délai maximal 5 s) et enregistre le résultat. Les statuts ultérieurs arrivent par webhook.

### Parcours d'une campagne
1. L'audience est figée, puis découpée en lots de 500 destinataires. Pour 8 M de personnes : 16 000 lots suivis en base, pas 8 M de lignes.
2. Le planificateur alimente la file **progressivement**, ce qui rend la pause possible.
3. Le worker lit préférences et adresses par lot. À 5 000/s, cela fait environ 10 lots/s : **aucun cache de préférences n'est nécessaire**, donc aucun risque de désinscription ignorée à cause d'un cache périmé.
4. Les résultats individuels vont vers la base analytique, pas dans PostgreSQL.

Heures calmes et plafond de fréquence (par exemple 3 messages marketing/jour) s'appliquent au marketing, jamais aux alertes de sécurité.

### Parcours de lecture : consulter l'état d'un envoi
`GET /v1/notifications/{id}` vérifie que l'appelant est propriétaire, puis lit la notification et ses envois par clé. L'état peut avoir quelques secondes de retard sur le fournisseur.

## 4. API et données

```http
POST /v1/notifications
Idempotency-Key: order-8421-shipped

{ "user_id": "…", "type": "order_shipped",
  "variables": { "order_ref": "8421" },
  "expires_at": "2027-01-05T18:00:00Z" }

→ 202 { "id": "…", "status": "accepted" }
```

L'appelant choisit un **type** ; le catalogue des types fixe la priorité, les canaux, la catégorie légale et le modèle. Un service ne peut donc pas déclarer sa promotion « critique ».

Autres routes :
- `GET /v1/notifications/{id}`
- `PUT /v1/users/{id}/preferences`
- `POST` et `DELETE /v1/devices`
- `POST /v1/campaigns`, puis `/approve`, `/pause`, `/cancel`
- `POST /v1/webhooks/{provider}`

| Table | Clé et accès principal | Remarque |
|---|---|---|
| `notification_types` | `type` | Priorité, canaux, catégorie, services autorisés |
| `contact_points` | `user_id` | Email et téléphone chiffrés, statut vérifié |
| `devices` | `user_id` ; `token` unique | Un token change de propriétaire à la connexion |
| `preferences` | `(user_id, category, channel)` | Refus ou accord |
| `consent_log` | `(user_id, date)` | Preuve : date, source, version du texte |
| `suppressions` | `(channel, empreinte HMAC de l'adresse)` | Rebonds définitifs, plaintes, STOP |
| `idempotency_keys` | **unique** `(service, clé)` | Conservée 48 h, avec empreinte de la requête |
| `notifications`, `deliveries` | `id`, `user_id + date` | Partitionnées par jour, 30 jours |
| `outbox` | ordre d'insertion | Purgée après publication |
| `campaigns`, `campaign_chunks` | `(campaign_id, chunk_no)` | Reprise après interruption |

**Piège à éviter** : dans PostgreSQL, une contrainte unique sur une table partitionnée doit inclure la clé de partition. Sur `notifications`, elle laisserait passer le même message à cheval sur minuit, d'où la table `idempotency_keys` séparée.

## 5. Garanties par opération

« Exactement une fois » est impossible de bout en bout : un worker peut s'arrêter après l'envoi et avant l'enregistrement. Il faut choisir le moindre mal selon le cas.

| Opération | Choix | Conséquence acceptée |
|---|---|---|
| Création via l'API | Cohérence forte | Refus si la base est indisponible |
| Désinscription | Cohérence forte, lue sur le primaire | Un message déjà en vol peut encore arriver |
| Push et email transactionnels | Au moins une fois | Doublon rare, atténué par l'identifiant de regroupement (push) |
| SMS | Relance seulement si le refus est **explicite** | Si la réponse est incertaine, pas de relance automatique ; l'utilisateur dispose de « Renvoyer le code » |
| Marketing | Au plus une fois (marqué avant l'envoi) | Quelques messages perdus plutôt que doublés |
| Statistiques | À terme | Quelques minutes de retard |

**Relances** : erreurs temporaires seulement, 5 essais au plus, délai exponentiel avec aléa, jamais après `expires_at`. Ensuite, file d'erreurs avec alerte. Un token push déclaré invalide est supprimé, pas relancé.

**Secours push → SMS** : réservé aux alertes critiques, si l'application n'a pas accusé réception sous 30 s. L'acceptation par APNs ou FCM ne prouve pas l'affichage.

## 6. Pannes et premier goulot

| Panne | Effet pour l'utilisateur | Détection | Réaction | Perte |
|---|---|---|---|---|
| Fournisseur SMS ou email | Retard bref | Taux d'erreur, latence | Disjoncteur puis fournisseur B | Non ; doublon possible en email |
| Fournisseur **lent** | Retard sur ce canal | Âge du plus vieux message | Délai maximal, pools séparés par canal | Non |
| APNs ou FCM | Push retardés | Taux d'erreur | Attente ; email ou SMS pour le critique | Messages expirés |
| PostgreSQL (primaire) | API refusée pendant la bascule | Sonde de santé | Secours synchrone dans une autre zone ; les services appelants réessaient | Non |
| File de messages | Retard | Outbox qui grossit | Les messages restent en base, publication ensuite | Non |
| Redis | Campagnes en pause | Sonde | Limite de débit locale pour le transactionnel | Quelques doublons marketing possibles à la reprise |
| Mauvais déploiement | Envois erronés ou bloqués | Déploiement canari, taux d'échec | Retour arrière, arrêt global du marketing | Messages déjà partis irrécupérables |
| Région | Arrêt | Sonde externe | Restauration dans une autre région | Jusqu'à 5 min |

**Après une restauration, garder les campagnes en pause** : les désinscriptions des dernières minutes peuvent avoir disparu. Il faut d'abord les réconcilier avec les listes d'exclusion des fournisseurs.

**Premier goulot** : en campagne, les quotas des fournisseurs ; au quotidien, les écritures PostgreSQL (de l'ordre de 10 000 lignes/s en pic, à regrouper et à valider par un test de charge).

**Points uniques** : APNs et FCM n'ont pas d'équivalent. Le fournisseur email B doit recevoir un peu de trafic réel en permanence, sinon sa réputation d'expéditeur sera insuffisante le jour de la bascule.

**Alertes prioritaires** : âge du plus vieux message par file, p95 des codes, taux d'échec par fournisseur, taux de plaintes email, dépense SMS par heure et par pays.

## 7. Sécurité et vie privée

| Risque | Mesure |
|---|---|
| **Fraude aux SMS surtaxés** (envois massifs vers des numéros complices) | Pays autorisés, limites par numéro, IP et préfixe, budget horaire avec coupure |
| Envoi massif erroné ou malveillant | MFA, validation par une **seconde personne**, envoi test, arrêt d'urgence |
| Service interne compromis | Identité de service de courte durée, types autorisés par service, quotas |
| Accès aux données d'autrui | Contrôle de propriété côté serveur sur les préférences, appareils et notifications |
| Faux webhooks | Vérification de la signature et de l'horodatage, traitement idempotent |
| Fuite de codes | Jamais dans les logs ni l'analytique ; chiffrés en transit et dans la file, expiration 5 min |
| Contenu visible sur écran verrouillé | Texte neutre, détail après ouverture de l'application |
| Appareil partagé ou revendu | Token dissocié à la déconnexion |
| Injection dans les modèles | Échappement automatique, variables typées, liens limités à vos domaines |
| Usurpation de votre domaine | SPF, DKIM et DMARC ; sous-domaines distincts pour transactionnel et marketing |

**À faire valider par votre DPO ou juriste** (si vous visez l'UE) :
- consentement au marketing par canal, et preuve conservée ;
- désinscription en un clic par email et STOP par SMS ;
- absence de promotion dans un message transactionnel ;
- contrats de sous-traitance et transferts hors UE ;
- pixels de suivi d'ouverture ;
- durées de conservation, effacement, et nécessité d'une analyse d'impact ;
- horaires autorisés des SMS commerciaux, variables selon les pays.

## 8. Coût mensuel (ordre de grandeur, tarifs à vérifier)

| Poste | Hypothèse | Montant |
|---|---|---|
| **SMS** | 6 M × ≈ 0,05 € | **≈ 300 000 €** |
| Email | ≈ 124 M × ≈ 0,10 € pour mille | ≈ 12 000 € |
| Push | Pas de facturation au message par APNs et FCM | ≈ 0 € |
| Infrastructure | Base, files, workers, logs | ≈ 5 000 à 15 000 € |

Remplacer la moitié des SMS par des passkeys, une application d'authentification ou le push économiserait environ 150 000 €/mois : bien plus que n'importe quelle optimisation d'infrastructure.

## 9. Décision d'architecture

| Option | Pour | Contre | Verdict |
|---|---|---|---|
| **A. PostgreSQL + files managées** | Relance et délai par message, transactions, peu d'exploitation | Pas de relecture longue de l'historique | **Retenue** |
| B. Kafka + base wide-column (Cassandra, ScyllaDB) | Très haut débit, relecture, nombreux consommateurs | Relances individuelles à construire, exploitation lourde, injustifié à 350/s | Écartée pour l'instant |
| C. Plateforme du marché (Braze, OneSignal…) | Mise en service rapide, outils marketing inclus | Coût au volume, dépendance, données chez un tiers | **À chiffrer** avant de construire, surtout pour le marketing |

Le langage importe peu ici : prenez celui que votre équipe exploite déjà.

**Seuils d'évolution**

| Signal mesuré | Évolution |
|---|---|
| Base > 70 % de CPU ou d'E/S en pic, après optimisation | Déplacer `deliveries` vers une base clé-valeur |
| Plus de 3 consommateurs indépendants, ou besoin de relire plusieurs jours | Journal partitionné de type Kafka |
| Campagne à terminer en moins de 10 min | Hausse des quotas fournisseurs **d'abord**, workers ensuite |
| Obligation de résidence des données, ou RTO régional < 1 h | Seconde région |

## 10. Plan de réalisation

1. **Transactionnel** : API, idempotence, outbox, un fournisseur par canal, préférences, exclusions, anti-fraude SMS.
2. **Résilience** : second fournisseur SMS et email, disjoncteurs, webhooks, tableaux de bord, restauration testée.
3. **Campagnes** : découpage, approbation, pause, heures calmes, montée progressive de la réputation email.
4. **Validation avant généralisation** : test avec des fournisseurs simulés, à 1 250 demandes/s **et** 5 000 push/s simultanés. Critère : p95 des codes toujours < 5 s. Puis coupure volontaire d'un fournisseur, de Redis et du primaire.

## Questions qui peuvent changer la conception

1. **Quel volume de SMS, et vers quels pays ?** Cela détermine le budget et le risque de fraude.
2. **Quelle part de marketing ?** Si elle domine, l'option C devient sérieuse pour cette partie.
3. **Dans quel délai une campagne doit-elle toucher tout le monde ?** Une alerte à tous en 5 min demanderait 30 000 push/s, donc des quotas négociés.
4. **Un ou plusieurs clients (multi-tenant), et un secteur régulé ?** Cela change l'isolation des données et le niveau d'exigence.
5. **Quel cloud et quelle équipe d'exploitation ?** Cela fixe les produits concrets.

Commencez par les questions 1 et 2 : elles décident du budget et de ce qu'il faut réellement construire. Avec vos réponses, je peux passer au schéma SQL, au contrat OpenAPI ou à la première étape du code.
