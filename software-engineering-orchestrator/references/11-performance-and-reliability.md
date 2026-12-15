# 11 — Performance & Reliability Engineering

## Objectif

Concevoir des logiciels qui fonctionnent correctement **dans des conditions réelles** : charge, pannes partielles, latences réseau, ressources limitées. Remplacer les affirmations générales (« c'est rapide », « c'est robuste ») par des **objectifs mesurables et mesurés**.

## Périmètre

- **Inclus** : profilage, optimisation CPU/mémoire/requêtes, cache, concurrence, asynchronisme, scalabilité, répartition de charge, tolérance aux pannes (timeouts, retries, circuit breaker, rate limiting), objectifs de service (SLA/SLO/SLI), RTO/RPO, sauvegarde et reprise, tests de résilience.
- **Exclus** : mise en place des outils d'observabilité (10), optimisation de schéma détaillée (04).
- **Profil** : Architect + DevOps.

## Compétences

- Mesurer avant d'optimiser ; identifier le goulot réel.
- Raisonner en percentiles (p50, p95, p99), pas en moyennes.
- Concevoir des appels réseau robustes (timeouts, retries idempotents, backoff avec gigue).
- Choisir une stratégie de cache et d'invalidation.
- Gérer la concurrence (verrous, transactions, idempotence, files).
- Définir SLO, RTO, RPO avec le métier et les vérifier.

## Méthodes

### Objectifs de service

| Terme | Définition | Exemple |
|---|---|---|
| **SLI** | Indicateur mesuré | % de requêtes HTTP < 500 ms et sans erreur 5xx |
| **SLO** | Objectif interne sur un SLI, sur une fenêtre | 99,5 % sur 30 jours glissants |
| **SLA** | Engagement contractuel (avec pénalités), moins strict que le SLO | 99 % mensuel |
| **Budget d'erreur** | 100 % − SLO | 0,5 % ≈ 3 h 36 min / 30 jours |
| **RTO** | Durée maximale d'indisponibilité après incident | 4 h |
| **RPO** | Perte de données maximale admissible | 15 min |

Repères de disponibilité (sur 30 jours) : 99 % ≈ 7 h 12 ; 99,5 % ≈ 3 h 36 ; 99,9 % ≈ 43 min ; 99,99 % ≈ 4 min 19 s. Chaque « 9 » supplémentaire augmente fortement coût et complexité : le justifier par le besoin métier.

### Patterns de résilience

| Pattern | Rôle | Règles |
|---|---|---|
| **Timeout** | Ne jamais attendre indéfiniment | Sur tout appel réseau/BD ; inférieur au timeout de l'appelant |
| **Retry** | Absorber les erreurs transitoires | Uniquement opérations idempotentes ou avec clé d'idempotence ; backoff exponentiel + gigue ; nombre limité ; pas sur 4xx |
| **Circuit breaker** | Arrêter d'appeler une dépendance en panne | Seuils d'ouverture, période semi-ouverte, réponse de repli |
| **Bulkhead** | Isoler les ressources (pools séparés) | Une dépendance lente ne consomme pas tous les threads |
| **Rate limiting** | Protéger contre l'abus et la surcharge | Par client/clé ; réponse 429 + `Retry-After` |
| **Load shedding / backpressure** | Rejeter tôt plutôt que s'effondrer | Files bornées |
| **Idempotence** | Rejouer sans effet double | Clé d'idempotence côté serveur pour paiements, commandes |
| **Dégradation gracieuse** | Fonction réduite plutôt qu'erreur | Recommandations désactivées si service indisponible |
| **Outbox transactionnelle** | Publier un événement de façon fiable avec une écriture en base | Table outbox + relais |

### Cache

| Niveau | Usage | Point d'attention |
|---|---|---|
| HTTP / CDN | Ressources statiques, réponses publiques | `Cache-Control`, ne jamais mettre en cache des réponses personnalisées en public |
| Applicatif (Redis, mémoire) | Résultats coûteux, lectures fréquentes | Invalidation, TTL, clés incluant le tenant/l'utilisateur |
| Base (index, vues matérialisées) | Agrégats | Rafraîchissement |

Mettre en cache uniquement ce qui est mesuré comme coûteux et fréquemment lu ; définir l'invalidation **avant** d'implémenter.

### Scalabilité

- **Verticale** (plus gros serveur) : simple, première option pour la plupart des applications.
- **Horizontale** (plus d'instances) : exige des services sans état (sessions externalisées), une base capable de suivre (réplicas en lecture, pooling de connexions), un répartiteur de charge.
- Traitements longs → tâches asynchrones (Celery, RQ, Sidekiq, Hangfire, BullMQ, files cloud) avec retries et file d'erreurs (DLQ).

## Procédures

### P1 — Diagnostiquer un problème de performance

1. **Définir** le symptôme mesurable (quel écran/endpoint, quel percentile, quelle charge).
2. **Reproduire** avec des données de volume réaliste.
3. **Mesurer** : APM/traces, profileur (py-spy, cProfile, async-profiler, dotnet-trace, Chrome DevTools Performance, `pprof`), logs de requêtes lentes.
4. **Identifier** le goulot (souvent : requêtes N+1, index manquant, appels réseau en série, sérialisation lourde, absence de pagination, rendu frontend excessif).
5. **Corriger** une chose à la fois.
6. **Re-mesurer** avec le même protocole ; consigner avant/après.
7. **Protéger** : test de performance ou budget en CI si le chemin est critique.

### P2 — Test de charge

1. Scénario basé sur l'usage réel (mix de requêtes, think time).
2. Profils : charge nominale, pic attendu (×2-3), stress (jusqu'à rupture), endurance (plusieurs heures pour les fuites mémoire).
3. Environnement représentatif, **jamais la production** sans autorisation explicite.
4. Critères de réussite : SLO tenus (p95, taux d'erreur), ressources sous les seuils.
5. Outils : k6, JMeter, Locust, Gatling.

### P3 — Définir la stratégie de sauvegarde et reprise

1. Avec le métier : RTO et RPO par système.
2. Choisir les mécanismes (sauvegardes, PITR, réplication, multi-zone) cohérents avec RPO/RTO et le budget.
3. Écrire la procédure de restauration (runbook).
4. **Tester** la restauration et mesurer le temps réel ; comparer au RTO.
5. Pour Enterprise : PRA documenté, exercices périodiques, scénarios (perte de zone, corruption, rançongiciel).

### P4 — Tests de résilience

Injecter des pannes en environnement de test : dépendance indisponible, latence élevée, base en lecture seule, disque plein, redémarrage d'instance. Vérifier timeouts, circuit breakers, messages d'erreur, absence de perte de données, reprise automatique. Le chaos engineering en production n'est envisageable qu'avec une maturité élevée et une autorisation explicite.

### Budgets indicatifs (à adapter aux exigences)

- API interactive : p95 < 300-500 ms côté serveur.
- Web : Core Web Vitals « bons » (LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 — vérifier les seuils actuels publiés par web.dev).
- Desktop : réponse à une action < 100 ms perçue comme instantanée ; > 1 s exige un indicateur ; tâches longues hors du thread UI.

## Outils

APM : OpenTelemetry + Grafana/Tempo/Jaeger, Azure Application Insights, AWS X-Ray, Datadog, Elastic APM. Profilage : py-spy, cProfile, async-profiler, JFR, dotnet-trace, pprof, Chrome DevTools, Lighthouse. Charge : k6, JMeter, Locust, Gatling. Résilience : bibliothèques Polly (.NET), Resilience4j (Java), tenacity (Python), cockatiel (Node) ; outils de chaos (Chaos Mesh, AWS FIS, Azure Chaos Studio).

## Livrables

- ENF de performance et de disponibilité chiffrées.
- SLI/SLO (Production+), RTO/RPO.
- Rapport de mesure (avant/après) ou de test de charge.
- Stratégie de sauvegarde et de reprise, runbook de restauration testé.
- Rapport de tests de résilience (Enterprise).

## Critères de qualité

- Toute optimisation est justifiée par une mesure, et son gain est mesuré.
- Tous les appels réseau ont un timeout ; les retries ne s'appliquent qu'aux opérations idempotentes.
- RTO/RPO définis et restauration testée (Production+).
- Les percentiles, pas les moyennes, sont rapportés.
- Les SLO sont réalistes et reliés à un besoin.

## Erreurs à éviter

- Optimisation prématurée ou intuitive sans mesure.
- Cache sans stratégie d'invalidation, ou cache partagé entre tenants.
- Retries agressifs qui amplifient une panne (« retry storm »).
- Promettre 99,99 % sans architecture ni équipe pour le tenir.
- Tester la charge en production sans accord.
- Confondre sauvegarde configurée et restauration vérifiée.
- Traitements longs dans le thread de requête HTTP ou le thread UI.

## Références utiles

- Google SRE Book et SRE Workbook (SLO, budgets d'erreur).
- AWS Builders' Library (timeouts, retries, backoff with jitter).
- Microsoft Azure Architecture Center — Cloud design patterns.
- web.dev (Core Web Vitals).
- Liés : [04](04-database-engineering.md), [10](10-devops-and-cloud.md), [03](03-software-architecture.md).
