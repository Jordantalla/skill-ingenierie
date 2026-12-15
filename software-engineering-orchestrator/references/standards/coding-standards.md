# Standard — Conventions de code

> Règles par défaut. **Les conventions existantes du projet priment** (configuration du linter, style des fichiers voisins). Détails et justifications : [05-clean-code-and-development.md](../05-clean-code-and-development.md).

## CS-1 Généralités

- CS-1.1 Le formatage est délégué à un outil (Prettier, black/ruff format, gofmt, dotnet format, rustfmt) configuré dans le dépôt.
- CS-1.2 Linter et type checker exécutés en local et en CI ; zéro erreur ; avertissements traités ou justifiés.
- CS-1.3 Langue des identifiants : celle du projet existant ; pour un nouveau projet, anglais pour le code, langue de l'équipe pour la documentation métier, de manière cohérente.
- CS-1.4 Encodage UTF-8, fins de ligne normalisées (`.gitattributes`), `.editorconfig`.

## CS-2 Nommage

- CS-2.1 Noms révélant l'intention ; pas d'abréviations obscures ; pas de nom générique (`data`, `info`, `manager`, `utils` fourre-tout).
- CS-2.2 Conventions du langage : `snake_case` (Python, Rust), `camelCase` (JS/TS/Java variables), `PascalCase` (types, C# méthodes), `UPPER_SNAKE_CASE` (constantes).
- CS-2.3 Booléens : `is_`, `has_`, `can_`, `should_`.
- CS-2.4 Fonctions : verbe + complément (`calculer_total_ttc`, `fetchInvoices`).

## CS-3 Structure

- CS-3.1 Une responsabilité par module/classe/fonction.
- CS-3.2 Fonctions courtes (repère : ≤ 40 lignes), peu de paramètres (repère : ≤ 4, sinon objet de paramètres).
- CS-3.3 Imbrication ≤ 3 niveaux ; retours anticipés.
- CS-3.4 Pas de dépendance cyclique entre modules.
- CS-3.5 Logique métier hors de l'UI, des contrôleurs et des scripts de migration.
- CS-3.6 Pas d'état global mutable ; dépendances injectées.

## CS-4 Erreurs

- CS-4.1 Aucune exception avalée silencieusement.
- CS-4.2 Exceptions spécifiques plutôt que génériques ; hiérarchie d'erreurs métier si utile.
- CS-4.3 Contexte ajouté en remontant (`raise ... from e`, `fmt.Errorf("...: %w", err)`).
- CS-4.4 Ressources libérées de façon déterministe.

## CS-5 Typage et données

- CS-5.1 Typage statique activé lorsque le langage le permet (TypeScript `strict`, mypy/pyright, nullable C#).
- CS-5.2 Montants en décimal exact ; dates avec fuseau ; identifiants typés si possible.
- CS-5.3 Objets immuables par défaut pour les valeurs.

## CS-6 Commentaires et documentation

- CS-6.1 Commenter le pourquoi, pas le quoi.
- CS-6.2 Docstrings/JSDoc/XML doc pour les API publiques : rôle, paramètres, retour, erreurs.
- CS-6.3 Pas de code commenté ; pas de TODO sans ticket.

## CS-7 Tests

- CS-7.1 Chaque comportement nouveau ou corrigé a un test.
- CS-7.2 Tests nommés par comportement ; Arrange/Act/Assert.
- CS-7.3 Tests déterministes et indépendants.

## CS-8 Git

- CS-8.1 Commits atomiques ; message impératif, résumé ≤ ~72 caractères, corps expliquant le pourquoi. Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`) si le projet l'utilise.
- CS-8.2 Une branche par changement ; PR petite et revue.
- CS-8.3 Jamais de secret, de fichier généré volumineux ou de dépendance vendorisée sans raison.
- CS-8.4 Ne pas réécrire l'historique partagé ; pas de force-push sans autorisation.
- CS-8.5 Tags de version SemVer sur les releases.

## CS-9 Sécurité

Appliquer [secure-development.md](secure-development.md) (entrées, injections, secrets, erreurs, crypto).

## CS-10 Spécificités Claude Code [Claude Code]

- CS-10.1 Lire un fichier avant de le modifier ; ne pas supposer son contenu.
- CS-10.2 Modifications minimales, dans le style du fichier.
- CS-10.3 Exécuter réellement les vérifications et rapporter leur sortie.
- CS-10.4 Ne pas créer de fichiers non nécessaires (documentation superflue, scripts temporaires laissés dans le dépôt).
- CS-10.5 Ne pas commit/push sans demande explicite.
