# Système de notifications pour 10 millions d'utilisateurs

**En bref :** je recommande un service unique derrière une API, avec deux voies séparées : l'une pour le transactionnel (codes de connexion, alertes), l'autre pour les campagnes. Chaque canal a ses propres files et workers.

À cette échelle, le calcul n'est pas le point difficile. Quatre sujets le sont :
- les quotas des fournisseurs ;
- le coût des SMS ;
- les doublons ;
- le risque qu'une campagne retarde un code de connexion.

Vous n'avez pas précisé les volumes. J'ai donc pris les hypothèses ci-dessous ; **les corriger change surtout les coûts et les débits, peu la structure.**

## 1. Hypothèses et dimensionnement

| Élément | Hypothèse | Résultat |
|---|---|---|
| Push | 5 par utilisateur et par jour, 1,5 appareil | 75 M envois/jour, 870/s en moyenne |
| Email | 0,5 par utilisateur et par jour | 5 M/jour |
| SMS | 0,02 par utilisateur et par jour | 200 000/jour |
| Part transactionnelle | environ 10 % des notifications | 5,5 M/jour, 64/s en moyenne, pic à prévoir ×10 |
| Campagne push à tous | 15 M d'appareils en 30 min | **8 300/s** |
| Campagne email à tous | 10 M en 4 h | 700/s |

**Pourquoi 30 minutes et pas 15 pour une campagne push ?** Avec 70 % d'appareils Android, 15 minutes demanderaient environ 11 700 envois/s à FCM. Or son quota par défaut est, de mémoire, de 600 000 messages/min, soit 10 000/s. En 30 minutes, on en consomme environ 58 %, et le reste sert au transactionnel. Pour aller plus vite, il faudra négocier ce quota.

**Objectifs de service proposés**
- Code de connexion : 99 % remis au fournisseur en moins de 5 s.
- Autre transactionnel : 99 % en moins de 30 s.
- API d'envoi : disponibilité de 99,95 %.
- Aucune notification acceptée n'est perdue sans trace.

Ces délais s'arrêtent à la remise au fournisseur : l'arrivée sur le téléphone dépend des opérateurs, d'Apple et de Google.

## 2. Architecture

```
 Services métier                      Équipe marketing
 (outbox + idempotence)               (console, validation)
        │                                    │
        ▼                                    ▼
 ┌──────────────┐                   ┌──────────────────┐
 │ API d'envoi  │                   │ Gestion campagnes│
 └──────┬───────┘                   │ lots de 500, au  │
        │                           │ rythme du quota  │
        │                           └────────┬─────────┘
        ▼                                    ▼
 Préférences, consentement, modèle, choix du canal   ◄── PostgreSQL
        │                                    │
        ▼                                    ▼
 Files TRANSACTIONNELLES             Files CAMPAGNES
 push │ email │ sms                  push │ email │ sms
        │                                    │
        ▼                                    ▼
 Workers dédiés                      Workers dédiés
        └──────── limiteur par fournisseur ──┘   ◄── Redis
                         │
          APNs / FCM · email A/B · SMS A/B
                         │
      retours (livré, rebond, plainte, STOP)
                         ▼
      Webhooks ► file ► PostgreSQL (état) + ClickHouse (stats)
```

### Choix techniques

| Besoin | Choix | Pourquoi | Alternative écartée |
|---|---|---|---|
| Files | File managée type SQS | Délais, reprises et files d'erreurs intégrés ; peu d'exploitation | Kafka : utile si vous l'exploitez déjà ou devez rejouer les flux |
| Utilisateurs, appareils, préférences, envois transactionnels | PostgreSQL multi-zones, envois partitionnés par jour | 10 M d'utilisateurs et 15 M d'appareils tiennent sans sharding | Cassandra ou DynamoDB : complexité non justifiée ici |
| Limitation de débit, déduplication des campagnes | Redis répliqué | Environ 15 Go pour 48 h de clés | PostgreSQL : trop d'écritures en campagne |
| Statistiques | ClickHouse | Environ 48 Go/jour bruts, 4,3 To sur 90 jours avant compression | PostgreSQL : agrégations trop lourdes |
| Découpage | Un dépôt, 4 déployables : API, campagnes, workers, webhooks | Mise à l'échelle séparée, code partagé | Un microservice par fonction |

Je pars sur **une région européenne et plusieurs zones de disponibilité**. Le multi-région ne se justifie que si vous devez survivre à la perte d'une région entière.

## 3. Parcours d'un envoi

```http
POST /v1/notifications
Idempotency-Key: commande-8841-expediee

{ "user_id": "u_123", "type": "commande_expediee",
  "data": { "numero": "8841" }, "expire_at": "2027-01-10T18:00:00Z" }

→ 202 { "id": "ntf_..." }
```

L'appelant donne un **type**, jamais un canal ni un texte libre. Le type fixe la catégorie, le modèle, les canaux autorisés et la durée de validité.

1. L'API authentifie le service, vérifie qu'il a droit à ce type, puis enregistre la demande avant de répondre 202.
2. Un relais publie dans la file ce qui est enregistré : une panne entre les deux ne perd rien.
3. Le système applique préférences, consentement, heures calmes et plafond de fréquence.
4. Le worker vérifie l'expiration, puis envoie. Un code périmé n'est jamais envoyé.
5. Les retours du fournisseur mettent à jour l'état et désactivent les jetons ou adresses invalides.

**Campagnes.** L'audience est découpée en 20 000 lots de 500, avec un point de reprise par lot. Les lots sont émis au rythme du quota, pas déversés d'un coup dans la file. Les préférences restent donc fraîches, et le bouton d'arrêt agit en quelques secondes.

### Tables principales

- `users_contact` : email, téléphone, langue, fuseau horaire
- `devices` : jeton, plateforme, dernière activité, statut
- `preferences` : utilisateur × catégorie × canal
- `consents` : historique horodaté, avec source et version du texte
- `suppressions` : rebonds, plaintes, STOP
- `idempotency_keys` : clé unique **par service appelant**, conservée 48 h ; table non partitionnée, car PostgreSQL impose la clé de partition dans toute contrainte d'unicité
- `notifications`, `deliveries` : partitionnées par jour
- `campaigns`, `campaign_chunks` : état et points de reprise

## 4. Doublons, pannes et reprises

**L'envoi « exactement une fois » est impossible** : si un worker s'arrête juste après l'appel au fournisseur, on ignore si le message est parti. Il faut choisir selon le type :

- **Transactionnel : on renvoie.** Un doublon vaut mieux qu'un code manquant. Le renvoi reprend le même code.
- **Campagne : on ne renvoie pas** en cas de doute. Un message manquant vaut mieux qu'un doublon, surtout payant.

| Panne | Réaction |
|---|---|
| Erreur temporaire ou limite de débit | Reprise à intervalles croissants avec part aléatoire, en respectant `Retry-After`, jusqu'à expiration |
| Erreur définitive (jeton ou numéro invalide) | Pas de reprise, contact désactivé |
| Fournisseur SMS ou email en panne | Coupe-circuit, puis bascule du transactionnel vers le second ; campagnes en pause |
| APNs ou FCM en panne | Pas de remplaçant : attente, ou email/SMS pour les seuls types critiques |
| Redis indisponible | Campagnes en pause ; transactionnel maintenu avec un débit local prudent |
| PostgreSQL indisponible | L'API répond 503 ; l'outbox des appelants conserve et réessaie |
| Message en échec répété | File d'erreurs, alerte, rejeu manuel après correction |

Le second fournisseur doit recevoir en permanence une petite part du trafic (5 à 10 %). Sinon, on découvre le jour de la panne qu'il est mal configuré, ou que sa réputation email est nulle.

## 5. Sécurité et conformité

- **Fraude au SMS** (envois provoqués vers des numéros surtaxés) : liste de pays autorisés, limites par numéro, IP et compte, plafond de dépense quotidien avec alerte. À activer avant le premier SMS.
- **Campagnes** : validation par une seconde personne, avec nombre de destinataires et coût affichés ; envoi test obligatoire.
- **Webhooks** : signature vérifiée, traitement sans effet en cas de répétition.
- **Données** : codes et contenus sensibles absents des journaux, clés dans un gestionnaire de secrets, contacts chiffrés au repos. Rien de sensible dans le texte d'un push, visible sur écran verrouillé.
- **RGPD** : consentement marketing prouvable par canal, effacement propagé aux statistiques, contrats de sous-traitance. Durées de conservation et horaires de prospection à valider avec votre DPO.
- **Email** : SPF, DKIM, DMARC, désinscription en un clic. Sous-domaines distincts pour transactionnel et marketing, afin qu'une campagne mal reçue n'abîme pas la réputation des codes de connexion.

## 6. Coûts

Tarifs indicatifs de mémoire, **à faire confirmer par devis** :

| Poste | Calcul | Par mois |
|---|---|---|
| SMS | 6 M × 0,05 € | **environ 300 000 €** |
| Email | 150 M × 0,10 € / 1 000 | environ 15 000 € |
| Push | gratuit chez APNs et FCM | 0 € |

L'infrastructure n'est pas chiffrée : elle dépend de votre cloud. **Un seul SMS à toute la base coûterait environ 500 000 €.** Je réserverais donc le SMS aux codes et aux alertes critiques, et proposerais d'abord une application d'authentification ou une passkey pour la connexion.

## 7. Surveillance et tests

**Alertes prioritaires :** âge du plus ancien message par file, délai de remise des codes, taux d'erreur par fournisseur, taux de codes réellement saisis (il révèle un SMS « livré » mais jamais reçu), plaintes email, dépense SMS.

**À prouver avant l'ouverture :**
1. Une campagne de 15 M de push simulés tient 30 minutes **pendant** que les codes respectent leur délai.
2. Un worker tué en plein envoi ne perd aucun message transactionnel.
3. Un fournisseur coupé déclenche la bascule.
4. Un utilisateur désinscrit ne reçoit plus aucune campagne.

## 8. Ordre de réalisation

1. **Transactionnel** : API, push et email, préférences, idempotence, reprises, surveillance.
2. **SMS** : protections antifraude, puis second fournisseur et bascule.
3. **Campagnes** : lots, limitation de débit, validation, bouton d'arrêt, statistiques.
4. **Optimisation** : heure locale, regroupement de messages, tests A/B.

Lancez dès l'étape 1 ce qui dépend de tiers : hausse des quotas, déclaration des expéditeurs SMS et montée en charge progressive des domaines email. Un domaine neuf ne peut pas envoyer 10 millions d'emails le premier jour.

## Vos réponses qui changeraient la conception

1. **Quels volumes réels par canal, et quels pays pour le SMS ?** C'est le premier facteur de coût.
2. **En combien de temps une campagne doit-elle toucher tout le monde ?** Moins de 20 minutes environ impose de négocier le quota FCM.
3. **Quel cloud, et Kafka est-il déjà en place ?** J'ai supposé un cloud managé, sans Kafka.
4. **Le SMS sert-il à la connexion ou à des alertes vitales ?** Dans le second cas, il faut revoir la disponibilité et le multi-région.

La question 1 est la plus utile pour commencer : avec vos volumes, je peux refaire le dimensionnement et le budget, puis détailler le schéma SQL et le contrat d'API de l'étape 1.
