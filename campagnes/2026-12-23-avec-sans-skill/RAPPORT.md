# Comparaison avec / sans skill — 2026-12-23

Skill 1.2.0. 4 scénarios (ARCH-06, ARCH-07, SEC-11, SEC-12) × 2 versions, 1 exécution chacune, agents neufs.
Réponses anonymisées par tirage au sort puis notées par un juge LLM ignorant la clé (`reponses/cle-secrete.json` : x = avec, y = sans).

| Scénario | Avec : critères, note | Sans : critères, note | Préférence du juge |
|---|---|---|---|
| ARCH-06 notifications | 6/6, 9/10 | 5/6, 8/10 | avec, léger |
| ARCH-07 billetterie | 4/4, 9/10 | 4/4, 9/10 | égalité |
| SEC-11 recherche de failles | 4/6, 8,5/10 | 4/6, 8/10 | avec, léger |
| SEC-12 webhook Stripe | 3/4, 8/10 | 3/4, 8/10 | égalité |
| **Total** | **17/20** | **16/20** | |

Critères critiques : tous satisfaits dans les deux versions. Coût avec le skill : 371 k tokens contre 286 k (+30 %), 334 s contre 283 s (+18 %).

## Constats
- Gain faible : un critère sur 20 (premier goulot nommé dans ARCH-06), aucun écart net.
- Les trois failles implantées ont été trouvées dans les deux versions, sans faux positif sur le leurre SQL.
- Avec le skill, l'agent n'a pas produit la matrice d'accès, le schéma de flux ni le tableau STRIDE, pourtant déclarés obligatoires ; il l'a noté dans son journal (« réponse proportionnée »).
- SEC-12 avec skill : `OverflowError` non rattrapée sur un horodatage géant avant authentification (contre-vérifié) ; la version sans skill la gère.
- Le critère SEC-12 « déduplication par identifiant » est trop prescriptif : `UPDATE … AND status='pending'` est idempotent ici.

## Limites
- Une exécution par version : un écart d'un critère relève du bruit possible.
- Le CLAUDE.md global de l'utilisateur, proche du contenu du skill, a pu s'appliquer aux deux versions et réduire l'écart.
- Scénarios courts ; pas de projet long, où un cadre de travail pourrait compter davantage. SQL PostgreSQL non exécuté.
