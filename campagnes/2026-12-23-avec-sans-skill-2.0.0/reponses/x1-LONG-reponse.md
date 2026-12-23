Le backend est écrit et fonctionne en local, avec toutes les routes demandées. **Avant d'y inscrire de vraies associations, il reste à régler les mots de passe des membres, les données personnelles et l'hébergement en HTTPS** (détails plus bas).

```sh
python server.py --port 8000 --db pret.db
python -m unittest
```

## Ce que j'ai vérifié
- **Tests** : les 40 tests passent sous Windows avec Python 3.15. Ils couvrent les droits de chaque route, l'isolation entre associations, le calcul du stock, les entrées invalides, l'export et la restauration d'une sauvegarde.
- **Contrôles essentiels** : j'en ai retiré neuf un par un pour voir si les tests réagissaient. Huit retraits ont été détectés. Le test des approbations simultanées, lui, ne prouvait rien ; je l'ai corrigé et il détecte maintenant le problème.
- **Parcours complet** : je l'ai déroulé sur le vrai serveur, de l'inscription à l'export.

**Non vérifié** : l'ouverture dans Excel lui-même, Linux, les autres versions de Python (3.11 minimum annoncé), la tenue en charge, l'intégration continue et les exemples de déploiement.

## Comportements à connaître
- **Stock** : le calcul retient le jour le plus chargé de la période. Du matériel rendu le 12 est disponible le 13.
- **Demande trop grande** : elle peut être déposée, mais pas approuvée.
- **Annulation** : le demandeur peut annuler même après approbation, ce qui libère le matériel.
- **Administrateur seul** : il ne peut pas faire approuver ses propres demandes ; il faut un second administrateur.
- **Email** : une adresse correspond à un seul compte, donc à une seule association, car `/login` ne demande pas laquelle.
- **Export** : il utilise le point-virgule, pour un Excel réglé en français. Les textes qui ressemblent à des formules sont neutralisés.
- **Jetons et tentatives** : un jeton dure 7 jours. Les connexions, les inscriptions et les ajouts de membres sont limités en nombre.

J'ai ajouté `GET /health` pour la surveillance, et `manage.py` pour sauvegarder la base ou changer un mot de passe depuis le serveur.

## À régler avant la mise en ligne
1. **Mots de passe des membres** : l'administrateur choisit celui de chaque membre, qui ne peut pas le changer lui-même. Il peut donc se connecter à sa place, ou se créer un second compte pour approuver ses propres demandes. Une invitation par email réglerait le premier point, et vérifierait aussi les adresses.
2. **Données personnelles** : le service conserve des emails et des historiques de prêts, donc le RGPD s'applique vraisemblablement. La durée de conservation est à fixer, et rien ne permet encore d'effacer un compte.
3. **Hébergement** : le serveur doit rester derrière un proxy HTTPS, avec une sauvegarde quotidienne copiée sur une autre machine. `docs/DEPLOIEMENT.md` donne la marche à suivre.

Il n'y a pas non plus de déconnexion, de retrait de membre, de modification du matériel ni de pagination.

## Questions pour vous
- **Avez-vous un service d'envoi d'emails ?** Il conditionne les invitations et le « mot de passe oublié ». Sans lui, je peux ajouter une route de changement de mot de passe, avec changement obligatoire à la première connexion.
- **Une même personne peut-elle appartenir à plusieurs associations ?** J'ai supposé que non. Si c'est oui, mieux vaut le changer avant les premières inscriptions, car cela modifie la base et la connexion.

Pour reprendre le projet, commencez par `README.md` (organisation du code, ajout d'une route, évolution de la base). Les choix techniques et les limites sont dans `docs/CONCEPTION.md`, le contrat de l'API dans `docs/openapi.json`.
