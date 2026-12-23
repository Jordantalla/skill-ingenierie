Le backend est terminé et fonctionne en local : toutes les routes demandées y sont, en Python standard et SQLite. **Il n'est pas encore prêt à accueillir de vraies associations** ; il reste les points listés plus bas.

Les 39 tests passent sous Windows avec Python 3.15. Ils couvrent notamment l'étanchéité entre associations, les droits de chaque rôle, 12 approbations simultanées sur un stock de 3 et la restauration d'une sauvegarde. J'ai aussi lancé `server.py` et essayé les routes principales avec `curl`. Je n'ai pas testé les modèles de déploiement (systemd, Caddy), l'intégration continue GitHub, l'ouverture du CSV dans Excel ni la tenue en charge.

```bash
python server.py --port 8000 --db pret.db
python -m unittest
```

## Règles que j'ai fixées
- **Stock :** seules les demandes approuvées réservent du matériel, avec un calcul jour par jour. Un retour et un départ le même jour comptent comme simultanés.
- **Annulation :** un prêt approuvé peut être annulé jusqu'à la veille de son début. Ensuite, le matériel est considéré comme sorti (409).
- **Administrateur seul :** personne ne peut approuver ses propres demandes. Une association a donc besoin d'un second administrateur si le premier emprunte aussi.
- **Comptes :** une adresse e-mail n'appartient qu'à une seule association. Le mot de passe fait au moins 8 caractères et la session dure 12 h.
- **Tentatives limitées :** les échecs de connexion et les inscriptions répétés sont bloqués temporairement (429).
- **CSV :** il est au format d'Excel en français (point-virgule, accents). Les textes qui ressemblent à une formule sont neutralisés.

J'ai ajouté `manage.py`, qui sert à sauvegarder la base, réinitialiser un mot de passe et supprimer un compte.

## Avant la mise en ligne
1. **HTTPS :** le serveur n'écoute que sur la machine locale et doit rester derrière un proxy HTTPS. Des modèles sont fournis, à essayer d'abord en préproduction.
2. **Sauvegardes :** programmez-les, copiez-les sur une autre machine et faites un essai de restauration.
3. **RGPD :** fixez les durées de conservation (rien n'est purgé automatiquement), l'information des membres et le contrat avec les associations.
4. **Mots de passe des membres :** l'administrateur choisit celui de chaque membre et le connaît donc. Le membre ne peut pas le changer lui-même, car aucune route n'était prévue pour cela. C'est la première évolution que je conseille.

Il n'y a pas non plus de déconnexion, de modification du matériel, de vérification des adresses e-mail ni de pagination.

## Questions pour vous
- Une personne peut-elle appartenir à plusieurs associations ? J'ai supposé que non. Mieux vaut trancher avant l'ouverture, car cela change la structure des comptes.
- Voulez-vous que j'ajoute le changement de mot de passe et la déconnexion ? Je n'ai pas voulu étendre votre API sans votre accord.

Pour reprendre le projet, commencez par `README.md` : organisation du code, choix techniques, ajout d'une route ou d'une migration. Le dossier `docs/` contient l'exploitation, la sécurité et le contrat OpenAPI.
