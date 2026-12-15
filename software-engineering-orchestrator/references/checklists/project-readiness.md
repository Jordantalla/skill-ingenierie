# Checklist — Préparation du projet (avant développement)

> Usage : à la fin des phases 0-4, avant d'écrire le code de production. Statut par ligne : **C** Conforme · **NC** Non conforme · **PC** Partiellement conforme · **NV** Non vérifié · **NA** Non applicable (justifier si cela peut compter). Proportionner : pour un POC, seules les lignes marquées ★ sont attendues.

## Besoin et périmètre

| ID | Contrôle | Statut | Preuve / commentaire |
|---|---|---|---|
| PR-01 ★ | Le problème et les utilisateurs cibles sont formulés | | |
| PR-02 ★ | Le niveau de maturité visé est déterminé (POC/MVP/Production/Enterprise) | | |
| PR-03 | Les objectifs sont mesurables | | |
| PR-04 ★ | Le périmètre distingue inclus / exclus / plus tard | | |
| PR-05 | Les parties prenantes et décideurs sont identifiés | | |
| PR-06 ★ | Les hypothèses sont écrites | | |

## Exigences

| ID | Contrôle | Statut | Preuve / commentaire |
|---|---|---|---|
| PR-10 ★ | Les fonctionnalités Must sont listées | | |
| PR-11 | Chaque Must a un critère d'acceptation vérifiable | | |
| PR-12 | Les ENF sont chiffrées (performance, disponibilité, sécurité, accessibilité…) | | |
| PR-13 | Les rôles et permissions sont définis | | |
| PR-14 | Les cas d'erreur principaux sont spécifiés | | |
| PR-15 | Les ambiguïtés et contradictions ont été levées ou arbitrées | | |

## Faisabilité et risques

| ID | Contrôle | Statut | Preuve / commentaire |
|---|---|---|---|
| PR-20 | Les points techniques incertains ont fait l'objet d'un spike ou sont identifiés comme risques | | |
| PR-21 | Le registre des risques contient stratégie, propriétaire, échéance | | |
| PR-22 | Les dépendances externes (API, équipes, données) sont identifiées | | |
| PR-23 | Le budget (hébergement, licences, API payantes) est estimé | | |

## Sécurité et conformité

| ID | Contrôle | Statut | Preuve / commentaire |
|---|---|---|---|
| PR-30 ★ | Les données manipulées sont inventoriées et classées (personnelles, sensibles) | | |
| PR-31 | Un modèle de menace proportionné existe | | |
| PR-32 | Les exigences de sécurité sont définies (niveau ASVS cible si pertinent) | | |
| PR-33 | L'applicabilité réglementaire est analysée (RGPD, sectoriel), points à valider identifiés | | |

## Architecture et stack

| ID | Contrôle | Statut | Preuve / commentaire |
|---|---|---|---|
| PR-40 ★ | Le style d'architecture est choisi et justifié | | |
| PR-41 | Les décisions structurantes sont consignées en ADR | | |
| PR-42 | Le modèle de données initial est défini | | |
| PR-43 ★ | La stack est justifiée ; versions et licences vérifiées dans les sources officielles | | |
| PR-44 | La stratégie de tests est définie | | |
| PR-45 | La cible de déploiement et les environnements sont définis | | |

## Décision

- [ ] Prêt à démarrer le développement
- [ ] Prêt avec réserves : …
- [ ] Non prêt : …
