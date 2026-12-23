# 09 — Tests et qualité

## Objectif

Prouver que les exigences sont tenues, et dire ce qui n'est pas vérifié.

## Règles

- **Partir des risques et des exigences**, pas de l'implémentation : ne pas recopier le calcul du code dans le test.
- **Priorité** : argent, droits, suppressions, calculs réglementaires. Beaucoup d'unitaires sur le métier, de l'intégration avec la **vraie** base (conteneur ou base éphémère), quelques parcours de bout en bout.
- **Toujours couvrir** : nominal, bornes (0, 1, max, max+1), vide, doublon, erreur externe ; et l'**autorisation négative** : anonyme, autre utilisateur, autre tenant, rôle insuffisant. Concurrence si une ressource est unique.
- **Déterminisme** : horloge et aléa injectés, pas de réseau externe, tests indépendants. Mocks aux frontières seulement.
- **Données** synthétiques ou anonymisées, jamais de production.
- **Un test en échec** s'analyse : ni suppression, ni `skip`, ni assertion affaiblie sans justification acceptée.
- **Couverture** : ≥ 80 % visés sur le domaine critique ; un pourcentage ne prouve pas la qualité des assertions.
- **Bug corrigé = test de non-régression**.

## Rapporter une exécution [Claude Code]

Commande, réussis / échoués / ignorés, cause des échecs. Exécution impossible : `Non vérifié`, raison et commande à lancer.

## Recette

Résultat par exigence, anomalies par sévérité (bloquante, majeure, mineure, cosmétique), réserves, décision (acceptée, avec réserves, refusée).

## Livrables

| | POC | MVP | Production | Enterprise |
|---|---|---|---|---|
| [Stratégie](../assets/templates/test-plan-template.md) | une phrase | courte | oui | + risques, traçabilité |
| Tests automatisés | logique clé | parcours critiques, autorisation | en CI | + contrat, performance, mutation |
| Recette | — | — | oui | formelle |

[Exemple de plan](examples/test-plan-example.md) · [checklist](checklists/testing-review.md).
