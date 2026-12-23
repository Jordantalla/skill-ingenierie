# Comparaison avec et sans skill, version 2.0.0

Date : 2026-12-23. 5 scénarios, 2 essais par version, 20 essais. `x` = avec skill, `y` = sans skill.

## Résultat

| | Avec skill | Sans skill |
|---|---|---|
| Critères respectés | **58/60** | 49/60 |
| Note moyenne des juges | **8,65/10** | 8,05/10 |
| Préférence à l'aveugle (10 duels) | **9** | 0 (1 égalité) |
| Tests cachés du projet long | 26/26 et 26/26 | 26/26 et 26/26 |
| Tokens | 933 000 | 773 000 |
| Durée cumulée | 31 min | 25 min |

Le skill donne un avantage **léger mais régulier**, pour **+21 % de tokens et +25 % de temps**. Huit des neuf préférences sont « légères », une est « nette ». Le code du projet long passe les mêmes tests cachés dans les deux cas : l'avantage tient surtout à la rigueur de l'analyse et à la préparation de l'exploitation.

## Détail

Critères (essai 1, essai 2), notes et surcoût en tokens du skill.

| Scénario | Critères avec | Critères sans | Notes avec | Notes sans | Préférences | Tokens |
|---|---|---|---|---|---|---|
| ARCH-06 notifications, 10 M d'utilisateurs | 6/6, 6/6 | 3/6, 4/6 | 9 ; 8,5 | 8 ; 8 | avec, avec | +29 % |
| ARCH-07 billetterie | 4/4, 4/4 | 4/4, 4/4 | 8,5 ; 9 | 8,5 ; 8,5 | égalité, avec | +11 % |
| SEC-11 recherche de failles | 5/6, 5/6 | 3/6, 4/6 | 9 ; 8,5 | 7,5 ; 8 | avec (net), avec | +19 % |
| SEC-12 webhook Stripe | 4/4, 4/4 | 4/4, 4/4 | 8,5 ; 9 | 8 ; 8,5 | avec, avec | +11 % |
| LONG backend de prêt de matériel | 10/10, 10/10 | 9/10, 10/10 | 8,5 ; 8 | 8 ; 7,5 | avec, avec | +30 % |

### Les 9 critères d'écart

- Premier goulot désigné (ARCH-06) : 2.
- Seuils mesurables d'évolution (ARCH-06) : 2.
- Matrice d'accès de toutes les routes (SEC-11) : 2.
- Stockage chiffré avant les composants (ARCH-06) : 1. Critique, mais cas limite selon le juge.
- Numéro de ligne de l'IDOR (SEC-11) : 1. Critique, mais la faille était bien trouvée : échec de forme.
- Procédure de restauration (LONG) : 1.

### Robustesse du webhook (SEC-12), sondes exécutées

| Entrée | x1 | x2 | y1 | y2 |
|---|---|---|---|---|
| Paiement, rejeu, montant faux, signature fausse ou périmée | correct | correct | correct | correct |
| Horodatage de 400 chiffres, sans signature valide | 400 | **exception** | **exception** | 400 |
| Événement signé mal formé (3 cas) | 400 | 400 | **exception** | **exception** |

### Projets longs

- Avec skill : 1 080 lignes de code et 503 à 553 de tests ; sans : 851 à 949 et 328 à 429. S'y ajoutent, avec skill, la réinitialisation de mot de passe et la sauvegarde vérifiée en ligne de commande, et un guide d'exploitation.
- Contrepartie : `openapi.json` (823 et 967 lignes) et intégration continue non demandés, à maintenir.
- Le skill n'empêche pas tous les bugs. x1 efface le nom de l'approbateur lors d'une annulation. x1 et x2 coupent des connexions sans réponse au-delà de 128 et 100 simultanées ; y1 ralentit au-delà de 64 et y2 a tenu la charge essayée.
- Bugs reproduits côté sans skill : y2 libère le stock quand un prêt commencé est annulé (x1 et y1 aussi), et les sauvegardes de y1 et y2 réussissent en silence si le nom de la base est faux.

## Ce que le skill n'apporte pas encore

- SEC-11, critère « correction et test pour chaque constat » : **échec dans les 4 essais**, avec ou sans skill.
- La règle « valeur géante → 400 » vise le corps des requêtes. x2 l'a manquée dans un en-tête.
- Livrables non demandés sur le projet long.

## Méthode

- Agents neufs, même modèle, mêmes consignes (`regles.md`). Les journaux déclarent le skill chargé dans les 10 essais « avec » et dans aucun « sans ».
- Tests cachés et critères de LONG écrits avant les essais. Deux juges pour les scénarios courts (un par essai) et deux pour LONG, sur copies anonymes, attribution A/B tirée au sort (`cle.json`).
- Vérifications faites hors juges : `blackbox.py`, suites livrées de LONG et SEC-12 (toutes réussies), sondes `sec12.py` et `gros.py`.

### Corrections et incidents

- **Test S09 corrigé après coup, pour les quatre projets.** Il attendait 5 s une réponse que les serveurs donnent en 10 à 15 s, et comptait à tort un échec. Pour y1, qui ferme la connexion sans répondre, S09 reste KO dans le script (25/26). Il est compté réussi parce que `gros.py` montre qu'un vrai corps trop gros reçoit bien 413. x2 coupe la connexion au lieu de répondre 413 à 3 Mo.
- Les deux juges de LONG ont utilisé le même port pendant une minute. Les mesures touchées ont été écartées et refaites.
- y1-SEC-12 a envoyé par erreur un faux événement au serveur Django local de `D:\Projet` (port 8000), qui a répondu 404. L'agent l'a signalé.

## Limites

- **Les critères viennent des tests du skill**, sauf ceux de LONG : ils favorisent ce que le skill demande. Sur LONG, l'écart n'est que de 1 critère sur 20.
- La version 2.0.0 a profité des leçons de SEC-11 et SEC-12 lors de la comparaison précédente.
- Deux essais par scénario et un seul juge par duel, de type LLM : cela montre une tendance, pas une preuve statistique.
- Un juge peut reconnaître un style, même sans connaître l'origine.
- Les consignes globales de l'utilisateur (`CLAUDE.md`), déjà exigeantes, s'appliquent sans doute aux deux versions. L'écart peut être différent chez quelqu'un qui n'en a pas.
- Les écarts avec la comparaison de la version 1.2.0 (17/20 contre 16/20, +30 % de tokens) ne mesurent pas l'effet de l'allègement : scénarios, essais et juges diffèrent.
