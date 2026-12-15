# Exemple — ADR

> Exemple fictif (cas fil rouge [StockSite](architecture-example.md)). Template : [adr-template.md](../../assets/templates/adr-template.md).

---

# ADR-001 — Monolithe modulaire Django avec rendu serveur

- **Statut** : Accepté
- **Date** : 2026-03-14
- **Décideurs** : responsable technique, chef de projet
- **Exigences liées** : D1, D4, D5, EX-NF-01

## Contexte

StockSite est un MVP pour 25 utilisateurs internes, développé par deux développeurs maîtrisant Python. Le budget d'hébergement est inférieur à 150 €/mois. L'interface est majoritairement constituée de formulaires et de listes, utilisée sur tablettes dans des entrepôts au Wi-Fi instable. Une ouverture à d'autres organisations n'est pas prévue à 18 mois.

## Décision

Nous construisons une application **monolithique modulaire** en **Django**, avec **rendu HTML côté serveur** enrichi par **htmx**, et **PostgreSQL** comme unique base transactionnelle. Les modules métier sont des applications Django dont les dépendances sont contrôlées par import-linter en CI.

## Alternatives considérées

| Option | Avantages | Inconvénients | Raison du rejet |
|---|---|---|---|
| SPA React + API FastAPI | UI riche, séparation front/back | Deux bases de code, compétences React absentes, plus de surface (CORS, tokens) | Coût et compétences (D4) |
| Microservices (stock, référentiel, export) | Déploiement indépendant | Complexité d'exploitation, cohérence distribuée, coût | Aucun besoin de scalabilité indépendante ; équipe de 2 |
| Application desktop (PySide6) | Fonctionne hors-ligne | Déploiement sur tablettes Android impossible, synchronisation multi-sites complexe | Plateforme cible et multi-sites |

## Conséquences

**Positives**
- Une seule base de code, un seul déploiement ; productivité immédiate de l'équipe.
- Pages légères, adaptées à un réseau instable.
- Admin Django réutilisable pour le référentiel.
- Surface d'attaque réduite (sessions serveur, protection CSRF native).

**Négatives / risques**
- Hors-ligne complet non supporté (risque R-04, suivi pendant le pilote).
- Interactions très riches plus coûteuses à réaliser qu'avec une SPA.
- Discipline nécessaire pour préserver les frontières de modules (atténuée par import-linter).

## Conditions de révision

Revoir cette décision si : (1) le pilote confirme que la saisie en ligne est impraticable (R-04) ; (2) une ouverture multi-organisations est décidée ; (3) l'équipe dépasse ~8 développeurs avec des besoins de livraison indépendants.

---

> 💡 **Ce qui rend cet ADR utile** : le contexte est chiffré, les alternatives sont réelles et rejetées pour des raisons liées aux drivers, les conséquences négatives sont assumées, et les conditions de révision sont explicites.
