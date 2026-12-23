# Standard — Conventions de code

> **Les conventions du projet priment.** Démarche : [05](../05-clean-code-and-development.md).

- **CS-1 Outils.** Formatage délégué à un outil configuré dans le dépôt ; linter et typage strict (TypeScript `strict`, mypy ou pyright, nullable C#) en local et en CI ; UTF-8, `.editorconfig`, `.gitattributes`.
- **CS-2 Langue et noms.** Langue des identifiants du projet ; nouveau projet : code en anglais, documentation métier dans la langue de l'équipe. Noms révélant l'intention, pas de `data`, `manager` ou `utils` fourre-tout.
- **CS-3 Structure.** Repères : fonctions ≤ 40 lignes, ≤ 4 paramètres, imbrication ≤ 3. Logique métier hors de l'interface et des contrôleurs ; dépendances injectées aux frontières (base, réseau, horloge) ; pas de cycle ni d'état global mutable.
- **CS-4 Erreurs.** Rien d'avalé ; contexte ajouté en remontant ; ressources libérées de façon déterministe.
- **CS-5 Données.** **Argent en décimal exact**, instants avec fuseau, valeurs immuables par défaut.
- **CS-6 Commentaires.** Le pourquoi, pas le quoi ; API publiques documentées ; ni code commenté, ni TODO sans ticket.
- **CS-7 Tests.** Un test par comportement nouveau ou corrigé, nommé par ce comportement.
- **CS-8 Git.** Commits atomiques expliquant le pourquoi, convention du projet ; une branche par changement ; ni secret ni fichier généré volumineux ; pas de force-push sans autorisation.
- **CS-9 Livraison [Claude Code].** Diff minimal ; pas de fichier superflu (script temporaire, documentation non demandée) ; vérifications réellement exécutées ; pas de commit sans demande.
- **CS-10 Shell.** `set -euo pipefail`, variables citées ; PowerShell : `Set-StrictMode -Version Latest` et `$ErrorActionPreference = 'Stop'`.

Sécurité : [secure-development](secure-development.md).
