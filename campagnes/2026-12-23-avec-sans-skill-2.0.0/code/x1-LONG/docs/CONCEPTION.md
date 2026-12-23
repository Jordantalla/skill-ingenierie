# Conception

Niveau visé : MVP mis en ligne, avec de vraies données personnelles (emails, historique de prêts).
Hypothèse de charge : quelques centaines d'associations, quelques écritures par seconde au plus, un seul serveur.

## Décisions

| Décision | Raison | Alternative écartée |
|---|---|---|
| `http.server` multi-fils, un processus, derrière un proxy HTTPS | seule voie avec la bibliothèque standard ; le proxy apporte TLS | WSGI (`wsgiref`) : pas plus robuste sans serveur externe. FastAPI + PostgreSQL : à préférer si la contrainte tombe ou si la charge grandit |
| Une base commune, `association_id` partout | une migration et une sauvegarde pour tous | une base par association : isolation plus forte, exploitation plus lourde |
| Clés étrangères composées `(association_id, id)` | la base refuse un prêt mêlant deux associations, même si le code se trompe | contrôle dans le code seul |
| `BEGIN IMMEDIATE` autour de contrôle du stock + approbation | deux approbations simultanées ne peuvent pas dépasser le stock | lire puis écrire sans verrou |
| Jeton aléatoire, empreinte SHA-256 en base | révocable, inutilisable si la base fuit | JWT : pas de révocation simple |
| scrypt (N=2¹⁴, r=8, p=5) | disponible dans la bibliothèque standard | Argon2id : dépendance externe |
| CSV `;`, UTF-8 avec BOM | s'ouvre directement dans un Excel français | `,` : tout dans une colonne en réglage français |

## Menaces

| Menace | Contrôle | Test |
|---|---|---|
| Lire ou modifier les données d'une autre association | filtre commun `_visible`, 404, clés composées | `test_other_association_is_isolated`, `test_database_refuses_cross_association_loan` |
| Route livrée sans contrôle | accès déclaré dans la table des routes | `test_every_route_enforces_its_policy` |
| Membre agissant en administrateur | rôle relu en base à chaque requête | idem |
| S'approuver soi-même | contrôle et contrainte `CHECK` | `test_admin_cannot_approve_own_loan` |
| Surréservation par requêtes simultanées | transaction immédiate | `test_concurrent_approvals_never_overbook` |
| Deviner un mot de passe | 10 essais / 15 min par IP et email, 100 par IP, 100 par email | `test_login_is_rate_limited_even_in_parallel` |
| Savoir si un compte existe via `/login` | même message, même calcul | `test_login_failures_look_identical` |
| Formule piégée dans l'export | apostrophe devant `= + - @` | `test_csv_opens_in_excel_and_is_harmless` |
| Entrée malformée, corps géant, client lent | validation stricte, 64 Kio, 15 s, 128 connexions | `tests/test_http.py` |
| Fuite par les journaux | ni jeton, ni email, ni corps | relu, sans test |

## Limites connues

- **L'administrateur connaît le mot de passe initial des membres**, qui ne peuvent pas le changer par l'API. Il peut donc se connecter à leur place, ou créer un second compte et contourner la règle « pas sa propre demande ».
- Les emails ne sont pas vérifiés : on peut s'inscrire avec l'adresse d'un autre. `/signup` et `/members` répondent 409 si l'adresse est prise, ce qui révèle qu'un compte existe ; seule la limitation de débit freine ce sondage.
- Pas de déconnexion, de retrait de membre, ni de modification du matériel par l'API.
- `GET /loans` et l'export renvoient tout, sans pagination.
- Les compteurs de tentatives sont en mémoire : remis à zéro au redémarrage, et propres à un seul processus.

## Données personnelles

Collectées : email, empreinte du mot de passe, historique de prêts, adresse IP dans le journal. Le RGPD s'applique vraisemblablement. Restent à définir par le responsable du service : durée de conservation et purge, traitement des demandes d'effacement (aucune commande ne le fait), information des membres, contrat avec les associations et l'hébergeur. À faire valider par une personne compétente.
