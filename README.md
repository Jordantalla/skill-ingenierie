# Software Engineering Orchestrator

Skill pour Claude / Claude Code (format [Agent Skills](https://agentskills.io/specification)) qui encadre l'ingénierie logicielle de bout en bout : besoins, architecture, données, code, UX/UI, cybersécurité, conformité, tests, DevOps, performance, IA/LLM, documentation, maintenance et audit.

> L'objectif n'est pas de faire produire plus de code à Claude, mais de lui faire suivre une vraie démarche d'ingénierie : décisions justifiées, livrables vérifiables, sécurité intégrée, effort proportionné au projet.

## Contenu

```text
software-engineering-orchestrator/     ← le skill (répertoire à installer)
├── SKILL.md                           point d'entrée : règles, détection, routage
├── references/
│   ├── 00-core-principles.md … 15-technical-audit.md   principes + 15 modules : règles et livrables
│   ├── workflows/                     8 workflows (nouveau projet, bug, audit…)
│   ├── standards/                     8 standards (sécurité, system design, code, API…)
│   ├── checklists/                    7 checklists avec statuts
│   └── examples/                      4 exemples commentés (cas fil rouge)
├── assets/templates/                  9 templates de livrables
├── scripts/                           validateurs (Python 3.9+, bibliothèque standard)
└── tests/                             53 scénarios de validation + grille d'évaluation
docs/cahier-des-charges.md             spécification d'origine
```

## Installation

**Claude Code** — copier le répertoire du skill :

```powershell
# Pour tous vos projets
Copy-Item -Recurse software-engineering-orchestrator "$env:USERPROFILE\.claude\skills\"
```

```bash
# Linux / macOS
cp -r software-engineering-orchestrator ~/.claude/skills/
```

Ou, pour un seul projet, dans `.claude/skills/` à la racine de ce projet.

**Autres clients compatibles Agent Skills** : importer le répertoire `software-engineering-orchestrator` (ou une archive zip de celui-ci) selon la documentation du client.

Le skill se déclenche automatiquement sur les demandes d'ingénierie (« je veux créer une application… », « audite mon architecture », « analyse les risques de sécurité »…).

## Fonctionnement

1. **Détection** de la mission (nouveau projet, évolution, correction, refonte, revues, mise en production, reprise, question isolée).
2. **Niveau de maturité** (POC, MVP, Production, Enterprise) qui dimensionne les livrables.
3. **Chargement progressif** des seuls modules utiles.
4. **Workflow en 12 phases**, proportionné.
5. **Contrôle qualité** par checklists avec 5 statuts : Conforme, Non conforme, Partiellement conforme, Non vérifié, Non applicable.
6. **Autonomie contrôlée** : validation humaine obligatoire avant toute opération destructive, de production, coûteuse, d'installation de logiciel, sur des permissions sensibles ou transmettant des données à l'extérieur.
7. **Rapport de livraison** qui sépare ce qui est implémenté, exécuté, testé et vérifié.

## Validation

```bash
python software-engineering-orchestrator/scripts/run_skill_tests.py
```

Vérifie le frontmatter (spécification Agent Skills), l'arborescence, les sections et le budget de taille des fichiers, les liens internes, les fichiers orphelins, le routage depuis SKILL.md, les garde-fous de régression et le format des 53 scénarios.

L'évaluation **comportementale** (ce que fait Claude avec le skill) se fait en rejouant les scénarios de `tests/` avec un modèle, puis en les notant avec `tests/evaluation-matrix.md`. Pour générer la feuille de notation :

```bash
python software-engineering-orchestrator/scripts/run_skill_tests.py --sheet campagne.csv
```

## Principe de contenu

Depuis la version 2.0.0, le skill ne contient plus de cours : il garde les décisions, les accords à demander, les pièges peu évidents et les livrables attendus. Les sections « Compétences », « Méthodes » et « Outils » demandées au §8.4 du cahier des charges ont été retirées volontairement. Un budget de taille, contrôlé par les validateurs, évite que les fichiers regrossissent.

## Limites

- Les références réglementaires (RGPD, NIS2, DORA, AI Act, CRA…) et les versions d'outils sont datées : le skill demande de les vérifier dans les sources officielles. Ce n'est pas un avis juridique.
- La campagne comportementale complète porte sur la version 1.0.0 (historique dans `tests/evaluation-matrix.md`). Pour la 2.0.0, une comparaison à l'aveugle avec et sans skill (5 scénarios, 2 essais) montre un avantage léger mais régulier : 58 critères sur 60 contre 49, pour 21 % de tokens en plus. Le code produit passe les mêmes tests cachés dans les deux cas, et la plupart des critères viennent des tests du skill.

## Licence

MIT — voir [LICENSE](LICENSE).
