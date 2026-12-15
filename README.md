# Software Engineering Orchestrator

Skill pour Claude / Claude Code (format [Agent Skills](https://agentskills.io/specification)) qui encadre l'ingénierie logicielle de bout en bout : besoins, architecture, données, code, UX/UI, cybersécurité, conformité, tests, DevOps, performance, IA/LLM, documentation, maintenance et audit.

> L'objectif n'est pas de faire produire plus de code à Claude, mais de lui faire suivre une vraie démarche d'ingénierie : décisions justifiées, livrables vérifiables, sécurité intégrée, effort proportionné au projet.

## Contenu

```text
software-engineering-orchestrator/     ← le skill (répertoire à installer)
├── SKILL.md                           point d'entrée : règles, détection, routage
├── references/
│   ├── 00-core-principles.md … 15-technical-audit.md   15 modules de compétences
│   ├── workflows/                     8 workflows (nouveau projet, bug, audit…)
│   ├── standards/                     6 standards (sécurité, code, API, BD…)
│   ├── checklists/                    7 checklists avec statuts
│   └── examples/                      4 exemples commentés (cas fil rouge)
├── assets/templates/                  9 templates de livrables
├── scripts/                           validateurs (Python 3.9+, bibliothèque standard)
└── tests/                             48 scénarios de validation + grille d'évaluation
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
6. **Autonomie contrôlée** : validation humaine obligatoire avant toute opération destructive, de production, coûteuse, sur des permissions sensibles ou transmettant des données à l'extérieur.
7. **Rapport de livraison** qui sépare ce qui est implémenté, exécuté, testé et vérifié.

## Validation

```bash
python software-engineering-orchestrator/scripts/run_skill_tests.py
```

Vérifie le frontmatter (spécification Agent Skills), l'arborescence, les sections obligatoires des modules, les liens internes, les fichiers orphelins, le routage depuis SKILL.md, les garde-fous de régression et le format des 48 scénarios.

L'évaluation **comportementale** (ce que fait Claude avec le skill) se fait en rejouant les scénarios de `tests/` avec un modèle, puis en les notant avec `tests/evaluation-matrix.md`. Pour générer la feuille de notation :

```bash
python software-engineering-orchestrator/scripts/run_skill_tests.py --sheet campagne.csv
```

## Limites

- Les références réglementaires (RGPD, NIS2, DORA, AI Act, CRA…) et les versions d'outils sont datées : le skill demande de les vérifier dans les sources officielles. Ce n'est pas un avis juridique.
- Aucune campagne comportementale n'a encore été exécutée : les objectifs de la grille (§13.7 du cahier des charges) ne sont pas mesurés à ce jour.

## Licence

MIT — voir [LICENSE](LICENSE).
