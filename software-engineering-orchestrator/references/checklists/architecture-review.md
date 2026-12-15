# Checklist — Revue d'architecture

> Usage : conception (phase 3) ou revue d'un existant ([workflow](../workflows/architecture-review.md)). Statuts : C · NC · PC · NV · NA.

## Adéquation

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| AR-01 | Les drivers architecturaux (ENF déterminantes) sont identifiés | | |
| AR-02 | Chaque driver est satisfait par un mécanisme identifiable | | |
| AR-03 | La complexité est proportionnée à la maturité et à l'équipe (pas de sur-ingénierie) | | |
| AR-04 | Les alternatives ont été considérées et les choix consignés en ADR | | |

## Structure

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| AR-10 | Les modules sont alignés sur le métier, avec responsabilités claires | | |
| AR-11 | Aucune dépendance cyclique entre modules | | |
| AR-12 | La logique métier est isolée de l'UI et de l'infrastructure | | |
| AR-13 | Les interfaces entre composants sont explicites et documentées | | |
| AR-14 | Pas de module « dieu » ni de couche vide | | |

## Données

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| AR-20 | Chaque donnée a un propriétaire unique | | |
| AR-21 | La stratégie de cohérence (transactionnelle / à terme) est explicite | | |
| AR-22 | Aucune base partagée entre composants censés être indépendants | | |
| AR-23 | Multi-tenant : modèle d'isolation choisi, appliqué centralement, testé | | |

## Sécurité

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| AR-30 | Les frontières de confiance sont identifiées | | |
| AR-31 | Authentification et autorisation centralisées, côté serveur | | |
| AR-32 | Secrets gérés hors du code par un mécanisme défini | | |
| AR-33 | Surface d'attaque minimale (endpoints, ports, services) | | |
| AR-34 | Flux de données sensibles chiffrés en transit | | |

## Fiabilité et performance

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| AR-40 | Chaque appel réseau a un timeout | | |
| AR-41 | Retries limités aux opérations idempotentes, avec backoff | | |
| AR-42 | Points uniques de défaillance identifiés et acceptés ou traités | | |
| AR-43 | Les traitements longs sont asynchrones | | |
| AR-44 | La stratégie de montée en charge est connue (verticale/horizontale, état externalisé) | | |

## Exploitation et évolution

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| AR-50 | Le déploiement et la configuration par environnement sont définis | | |
| AR-51 | Logs, métriques et traces sont prévus | | |
| AR-52 | Sauvegarde et restauration sont conçues (RPO/RTO) | | |
| AR-53 | Les évolutions prévisibles sont possibles sans refonte | | |
| AR-54 | La documentation d'architecture correspond au code réel | | |
