# Plan de déploiement — [Application] [version]

| Version du plan | Date | Auteur | Statut |
|---|---|---|---|
| 0.1 | AAAA-MM-JJ | | Brouillon |

> Instructions : le déploiement en production n'est exécuté qu'après validation explicite. Références : [10-devops-and-cloud.md](../../references/10-devops-and-cloud.md), [production-readiness](../../references/workflows/production-readiness.md), [deployment-review](../../references/checklists/deployment-review.md).

## 1. Résumé

- Version / artefact : [tag, digest d'image, empreinte]
- Contenu : [lien CHANGELOG]
- Environnement cible : [...]
- Fenêtre : [date, heure, durée, fuseau]
- Impact utilisateur attendu : [aucun / coupure de X min]

## 2. Responsables

| Rôle | Nom | Contact |
|---|---|---|
| Décideur go/no-go | | |
| Exécutant | | |
| Vérification fonctionnelle | | |
| Astreinte | | |

## 3. Prérequis

- [ ] CI verte sur l'artefact
- [ ] Revue de sécurité et recette sans bloquant
- [ ] Sauvegarde réalisée et vérifiée à [heure]
- [ ] Migrations testées en environnement de test (durée mesurée : [...])
- [ ] Configuration et secrets de production en place
- [ ] Communication envoyée aux utilisateurs

## 4. Étapes

| # | Action | Commande / procédure | Durée | Vérification |
|---|---|---|---|---|
| 1 | | | | |

## 5. Vérifications post-déploiement

- [ ] Health checks
- [ ] Smoke tests : [liste des parcours]
- [ ] Taux d'erreur < [seuil] ; latence p95 < [seuil]
- [ ] Logs sans erreur nouvelle
- [ ] Période d'observation : [durée]

## 6. Critères et procédure de rollback

**Déclencher le rollback si** : [taux d'erreur > X % pendant Y min ; parcours critique KO ; corruption de données suspectée].

| # | Action | Commande / procédure |
|---|---|---|
| 1 | | |

Compatibilité des données : [la version N-1 fonctionne-t-elle avec le schéma migré ? sinon procédure de restauration]

## 7. Communication

| Moment | Destinataires | Message |
|---|---|---|
| Avant | | |
| Après (succès / rollback) | | |

## 8. Journal d'exécution

| Heure | Étape | Résultat | Commentaire |
|---|---|---|---|
| | | | |

## 9. Bilan

[Déroulement, incidents, actions de suivi]
