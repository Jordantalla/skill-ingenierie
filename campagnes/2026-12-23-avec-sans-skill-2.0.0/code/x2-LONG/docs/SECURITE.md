# Sécurité et données personnelles

## Matrice d'accès

Contrôlée par `ROUTES` (`pret/http_api.py`) pour le rôle et par `pret/services.py` pour l'association et le demandeur. Vérifiée par `tests/test_access.py`.

| Route | Anonyme | Membre | Autre membre | Admin | Autre association |
|---|---|---|---|---|---|
| `POST /signup`, `/login` | oui | oui | oui | oui | oui |
| `POST /members`, `/items` | 401 | 403 | 403 | oui | agit chez elle seulement |
| `GET /items` | 401 | oui | oui | oui | ne voit que le sien |
| `POST /loans` | 401 | oui | oui | oui | 404 |
| `GET /loans` | 401 | les siennes | les siennes | toutes | ne voit que les siennes |
| `GET /loans/ID` | 401 | la sienne | 404 | oui | 404 |
| `approve` | 401 | 403 | 403 | oui, sauf la sienne (403) | 404 (administrateur) |
| `reject` | 401 | 403 | 403 | oui | 404 (administrateur) |
| `cancel` | 401 | la sienne | 404 | la sienne, sinon 403 | 404 |
| `GET /export.csv` | 401 | 403 | 403 | oui | n'exporte que le sien |

## Menaces traitées

| Menace | Réponse |
|---|---|
| Lire ou modifier les données d'une autre association | association issue de la session, filtre SQL, clés étrangères composites |
| Se donner un rôle ou un statut par un champ ajouté | seuls les champs prévus sont lus |
| Deviner des mots de passe | scrypt, 10 échecs par compte et adresse IP, 100 par adresse IP, par quart d'heure |
| Savoir qui est inscrit via `/login` | même réponse et même calcul que le compte existe ou non |
| Vol de la base | mots de passe et jetons hachés |
| Double réservation par approbations simultanées | contrôle et écriture dans une même transaction exclusive |
| Formule piégée dans l'export Excel | cellules neutralisées par une apostrophe |
| Injection SQL | requêtes paramétrées partout |
| Saturation | taille des requêtes, connexions, délais et calculs scrypt bornés |

## Risques restants

- `/signup` et `/members` répondent 409 si l'adresse existe : on peut y tester une adresse, à débit limité. Le supprimer demande une vérification par e-mail.
- Pas de second facteur pour les administrateurs.
- Une attaque répartie sur beaucoup d'adresses IP contourne les compteurs, qui sont aussi remis à zéro au redémarrage.
- Les mots de passe très courants ne sont pas refusés (seule la longueur l'est).
- La base et les sauvegardes ne sont pas chiffrées par le programme : chiffrer le disque et les copies.
- Aucun audit ni test d'intrusion indépendant n'a été fait.

## Données personnelles (RGPD)

Données traitées : adresse e-mail, mot de passe haché, demandes de prêt, adresse IP dans les journaux.

`manage.py remove-user` ferme un compte et remplace son adresse ; les prêts restent dans l'historique sans identifier la personne. L'adresse subsiste dans les sauvegardes jusqu'à leur suppression ; les journaux ne contiennent que l'adresse IP et le numéro du compte.

À décider ou faire valider avant l'ouverture : durée de conservation des prêts et des journaux (aucune purge automatique), information des membres, contrat avec les associations et l'hébergeur, contact pour les demandes et les incidents.
