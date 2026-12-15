#!/usr/bin/env python3
"""Vérifie que l'arborescence du skill est complète et que chaque module
contient les sections exigées par le cahier des charges (§8.4).

Usage : python scripts/validate_structure.py [chemin_du_skill]
Code de sortie : 0 si conforme, 1 sinon.
"""
from __future__ import annotations

import sys
from pathlib import Path

REQUIRED_FILES = [
    "SKILL.md",
    "references/00-core-principles.md",
    "references/01-project-management.md",
    "references/02-requirements-engineering.md",
    "references/03-software-architecture.md",
    "references/04-database-engineering.md",
    "references/05-clean-code-and-development.md",
    "references/06-ui-ux-engineering.md",
    "references/07-cybersecurity-engineering.md",
    "references/08-compliance-and-privacy.md",
    "references/09-testing-and-quality.md",
    "references/10-devops-and-cloud.md",
    "references/11-performance-and-reliability.md",
    "references/12-ai-engineering.md",
    "references/13-technical-documentation.md",
    "references/14-maintenance-and-evolution.md",
    "references/15-technical-audit.md",
    "references/workflows/new-project.md",
    "references/workflows/existing-project.md",
    "references/workflows/bug-fixing.md",
    "references/workflows/refactoring.md",
    "references/workflows/security-review.md",
    "references/workflows/architecture-review.md",
    "references/workflows/production-readiness.md",
    "references/workflows/project-handover.md",
    "references/standards/secure-development.md",
    "references/standards/coding-standards.md",
    "references/standards/api-design.md",
    "references/standards/database-standards.md",
    "references/standards/accessibility.md",
    "references/standards/documentation-standards.md",
    "references/checklists/project-readiness.md",
    "references/checklists/architecture-review.md",
    "references/checklists/security-review.md",
    "references/checklists/code-review.md",
    "references/checklists/database-review.md",
    "references/checklists/testing-review.md",
    "references/checklists/deployment-review.md",
    "references/examples/architecture-example.md",
    "references/examples/threat-model-example.md",
    "references/examples/adr-example.md",
    "references/examples/test-plan-example.md",
    "assets/templates/project-charter.md",
    "assets/templates/requirements-specification.md",
    "assets/templates/technical-specification.md",
    "assets/templates/adr-template.md",
    "assets/templates/risk-register.md",
    "assets/templates/threat-model-template.md",
    "assets/templates/test-plan-template.md",
    "assets/templates/audit-report-template.md",
    "assets/templates/deployment-plan.md",
    "assets/diagrams/README.md",
    "scripts/validate_structure.py",
    "scripts/validate_frontmatter.py",
    "scripts/check_references.py",
    "scripts/run_skill_tests.py",
    "tests/test-discovery.md",
    "tests/test-project-creation.md",
    "tests/test-security.md",
    "tests/test-architecture.md",
    "tests/test-development.md",
    "tests/test-compliance.md",
    "tests/test-regression.md",
    "tests/evaluation-matrix.md",
]

# Sections exigées dans chaque module numéroté 01 à 15 (cahier des charges §8.4).
# Chaque entrée est une liste de titres acceptés (insensible à la casse, recherche
# d'un titre Markdown contenant l'un des libellés).
MODULE_SECTIONS = {
    "objectif": ["objectif"],
    "périmètre": ["périmètre"],
    "compétences": ["compétences"],
    "méthodes": ["méthodes"],
    "procédures": ["procédure"],
    "outils": ["outils"],
    "livrables": ["livrables"],
    "critères de qualité": ["critères de qualité"],
    "erreurs à éviter": ["erreurs à éviter"],
    "références": ["références utiles"],
}

MIN_MODULE_LINES = 120


def headings(text: str) -> list[str]:
    return [line.lstrip("#").strip().lower() for line in text.splitlines() if line.startswith("#")]


def validate(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED_FILES:
        path = skill_dir / rel
        if not path.is_file():
            errors.append(f"Fichier manquant : {rel}")
        elif path.stat().st_size == 0:
            errors.append(f"Fichier vide : {rel}")

    for path in sorted((skill_dir / "references").glob("[01][0-9]-*.md")):
        if path.name.startswith("00-"):
            continue
        text = path.read_text(encoding="utf-8")
        heads = headings(text)
        for section, labels in MODULE_SECTIONS.items():
            if not any(label in h for h in heads for label in labels):
                errors.append(f"{path.name} : section '{section}' absente")
        n = len(text.splitlines())
        if n < MIN_MODULE_LINES:
            errors.append(f"{path.name} : {n} lignes, trop court pour guider une situation réelle (min {MIN_MODULE_LINES})")

    for path in skill_dir.rglob("*.md"):
        if path.read_text(encoding="utf-8").count("TODO-SKILL") > 0:
            errors.append(f"{path.relative_to(skill_dir)} : marqueur TODO-SKILL restant")
    return errors


def main(argv: list[str]) -> int:
    skill_dir = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errors = validate(skill_dir)
    if errors:
        print(f"[ÉCHEC] Structure : {len(errors)} anomalie(s)")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(f"[OK] Structure complète ({len(REQUIRED_FILES)} fichiers attendus, modules conformes).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
