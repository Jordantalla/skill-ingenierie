# 05 — Software Development & Clean Code

## Objectif

Produire un code **correct, compréhensible, maintenable, testable et sûr**, adapté au langage et aux conventions du projet, par incréments vérifiés.

## Périmètre

- **Inclus** : écriture, revue, refactoring et correction de code ; principes de conception ; design patterns ; gestion des erreurs ; typage ; conventions par langage ; gestion des dépendances.
- **Exclus** : architecture globale (03), stratégie de tests (09), sécurité détaillée (07 — mais les règles de codage sécurisé s'appliquent ici).
- **Profil** : Mode 3 — Senior Developer. Standard : [coding-standards.md](standards/coding-standards.md).

## Compétences

- Lire et comprendre un code existant avant d'y toucher.
- Écrire des fonctions courtes, à un seul niveau d'abstraction, aux noms explicites.
- Gérer les erreurs de façon explicite et cohérente.
- Rendre le code testable (dépendances injectées aux frontières, effets de bord isolés).
- Choisir un pattern **parce qu'il résout un problème présent**.
- Adapter les idiomes au langage réellement utilisé.

## Méthodes

### Principes — quand et comment

| Principe | Appliquer quand | Comment | Vérifier |
|---|---|---|---|
| **SRP** | Une classe/fonction a plusieurs raisons de changer | Extraire chaque responsabilité | Décrire l'unité en une phrase sans « et » |
| **OCP** | Des variantes s'ajoutent régulièrement (ex. formats d'export) | Strategy / polymorphisme | Ajouter une variante sans modifier le code existant |
| **LSP** | Héritage | Un sous-type respecte les contrats du parent | Les tests du parent passent avec l'enfant |
| **ISP** | Interfaces volumineuses | Interfaces ciblées par client | Aucun client n'implémente de méthode vide |
| **DIP** | Dépendance à l'I/O (BD, HTTP, fichiers, horloge) | Dépendre d'une abstraction injectée | Le domaine se teste sans BD ni réseau |
| **DRY** | Même règle métier à deux endroits | Une source de vérité | Changer la règle = un seul endroit |
| **KISS / YAGNI** | Toujours | Solution la plus simple pour l'exigence actuelle | Pas de paramètre ou classe sans usage |
| **Composition > héritage** | Réutilisation de comportement | Objets collaborateurs | Hiérarchies ≤ 2 niveaux en général |
| **Design by Contract** | Fonctions publiques, invariants métier | Préconditions validées, postconditions testées | Entrée invalide → erreur explicite |
| **Programmation défensive** | Frontières (entrées externes) | Valider, normaliser, rejeter tôt | Pas de validation redondante au cœur du domaine |

### Design patterns — usage justifié

| Pattern | Problème résolu | Signal de mauvais usage |
|---|---|---|
| Factory / Abstract Factory | Création dépendant d'une configuration ou d'un type | Factory pour une seule classe |
| Builder | Objets à nombreux paramètres optionnels | Objet à 3 champs |
| Singleton | Ressource unique *réelle* (rare) ; préférer l'injection d'une instance unique | État global caché, tests couplés |
| Adapter | Intégrer une API tierce sous une interface du domaine | Adapter sans changement d'interface |
| Strategy | Algorithmes interchangeables (tarification, export) | Une seule stratégie à vie |
| Observer / événements | Réactions découplées (notification après commande) | Chaînes d'événements impossibles à suivre |
| Repository | Isoler l'accès aux données du domaine | Repository générique qui ré-expose tout l'ORM |
| Unit of Work | Regrouper des modifications en une transaction | Doublon d'un ORM qui le fait déjà (SQLAlchemy Session, EF DbContext) |
| Decorator | Ajouter un comportement transversal (cache, log, retry) | Empilement illisible |
| Facade | Simplifier un sous-système complexe | Facade qui devient un « god object » |
| Command | Actions annulables, files de travaux, journalisation d'actions | Simple appel de fonction |
| State | Comportement dépendant d'un état avec transitions réglementées (commande, workflow) | Deux états |
| Dependency Injection | Testabilité, configuration des dépendances | Conteneur DI lourd pour 5 classes |

### Gestion des erreurs

- Distinguer : **validation** (entrée incorrecte → 400 / message utilisateur), **métier** (règle violée → 409/422), **authentification** (401), **autorisation** (403, ou 404 pour ne pas révéler l'existence), **ressource absente** (404), **infrastructure** (BD/réseau → retry éventuel, 503), **inattendue** (bug → 500, log complet, message générique).
- Ne jamais avaler une exception (`except: pass`, `catch {}`). Si une erreur est volontairement ignorée, le commenter et la journaliser.
- Attraper au bon niveau : là où l'on peut **décider** quoi faire ; sinon laisser remonter.
- Ne pas exposer de stack trace, de SQL ni de chemin interne à l'utilisateur.
- Libérer les ressources (context managers, `using`, `try-with-resources`, `defer`).

### Spécificités par langage (rappels)

| Langage | Points clés |
|---|---|
| Python | PEP 8, type hints + mypy/pyright, `ruff`, `pathlib`, context managers, pas d'arguments par défaut mutables, `logging` (pas `print`) |
| TypeScript/JavaScript | `strict: true`, ESLint, éviter `any`, `async/await` avec gestion des rejets, `===`, ne jamais `eval` |
| Java | Conventions Oracle/Google, `Optional` pour les retours absents, immutabilité, try-with-resources |
| C# | Conventions .NET, nullable reference types activés, `async` de bout en bout (pas de `.Result`), `using` |
| Go | `gofmt`, erreurs retournées et enveloppées (`%w`), `context.Context` pour timeouts |
| Rust | `clippy`, `Result` plutôt que `panic!` hors invariants, éviter `unwrap()` en production |
| C / C++ | Bornes vérifiées, RAII en C++, pointeurs intelligents, sanitizers (ASan/UBSan) en test |
| PHP | PSR-12, typage strict (`declare(strict_types=1)`), PDO préparé |
| Kotlin / Swift | Null-safety, coroutines/async structurés, pas de `!!` / force unwrap non justifié |
| SQL | Requêtes paramétrées, colonnes explicites, transactions explicites |
| Bash / PowerShell | `set -euo pipefail` ; citer les variables ; `Set-StrictMode -Version Latest` et `$ErrorActionPreference='Stop'` ; jamais d'entrée non validée dans une commande |

## Procédures

### P1 — Implémenter un incrément [Claude Code]

1. **Lire** : fichiers concernés, conventions, tests existants, `git status`.
2. **Planifier** : objectif, fichiers à modifier, modifications, tests à ajouter.
3. **Écrire le test** du comportement attendu (avant ou juste après le code), y compris un cas d'erreur.
4. **Implémenter** le minimum correct, dans le style du projet.
5. **Exécuter** : tests, linter, type checker, build. Lire réellement les sorties.
6. **Relire** le diff avec la [checklist de revue de code](checklists/code-review.md).
7. **Rendre compte** : fichiers modifiés, commandes exécutées, résultats réels, limites.

### P2 — Revue de code

Ordre de priorité : (1) correction et sécurité, (2) régressions et cas limites, (3) lisibilité et conception, (4) style (laisser au linter). Chaque remarque : localisation, problème, conséquence, proposition. Distinguer **bloquant** / **important** / **suggestion**.

### P3 — Écrire du code lisible

- Noms révélant l'intention (`montant_ttc`, pas `m2`) ; booléens en `est_`, `a_`, `is_`, `has_`.
- Fonctions : un seul niveau d'abstraction ; au-delà de ~40 lignes ou 4 paramètres, se demander s'il faut découper.
- Pas de nombres magiques : constantes nommées.
- Retour anticipé plutôt qu'imbrication profonde.
- Commentaires : le **pourquoi** (décision, contrainte, contournement), pas le quoi.
- Code mort supprimé (Git en garde l'historique).

### P4 — Ajouter une dépendance

Évaluer : nécessité (la bibliothèque standard suffit-elle ?), maintenance (dernière version, activité), popularité et réputation, licence, vulnérabilités connues (OSV, GitHub Advisories, `npm audit`, `pip-audit`), taille et dépendances transitives, compatibilité de version. Vérifier le **nom exact** du paquet (typosquatting) et ne pas inventer de nom. Épingler via le lockfile.

## Outils

Linters/formatters : ruff, black, ESLint, Prettier, Checkstyle, SpotBugs, dotnet format, golangci-lint, clippy, PHP_CodeSniffer, ShellCheck, PSScriptAnalyzer. Typage : mypy, pyright, tsc. Qualité : SonarQube/SonarCloud. Pre-commit : pre-commit, husky, lefthook.

## Livrables

- Code source conforme aux conventions, avec tests.
- Compte rendu d'incrément (fichiers, commandes, résultats).
- Rapport de revue de code (si demandé).
- Configuration des outils qualité (linter, formatter, type checker) dans le dépôt.

## Critères de qualité

- Les tests, le linter et le type checker passent (exécutés, pas supposés).
- Aucune exception avalée ; erreurs classées et traitées au bon niveau.
- Pas de duplication de règle métier.
- Noms explicites ; pas de nombres magiques.
- Aucune entrée externe utilisée sans validation ; aucune requête construite par concaténation.
- Aucun secret dans le code.
- Diff minimal et focalisé sur l'objectif.

## Erreurs à éviter

- Réécrire du code stable sans demande.
- Introduire un pattern ou une couche « pour plus tard ».
- Inventer une méthode d'API ou une option de bibliothèque : vérifier dans la documentation ou le code source de la version installée.
- Modifier des tests pour qu'ils passent au lieu de corriger le code.
- Désactiver une règle de linter ou un contrôle de typage pour faire passer le build sans justification.
- Mélanger refactoring et changement fonctionnel dans le même commit.
- Laisser des `print`/`console.log` de débogage ou du code commenté.

## Références utiles

- Guides officiels de style par langage (PEP 8, Effective Go, Rust API Guidelines, .NET coding conventions, Google style guides).
- « Clean Code », « Refactoring » (M. Fowler), « Design Patterns » (GoF) — appliquer avec discernement.
- OWASP Secure Coding Practices — Quick Reference Guide.
- Liés : [09](09-testing-and-quality.md), [14](14-maintenance-and-evolution.md), [standards/secure-development.md](standards/secure-development.md).
