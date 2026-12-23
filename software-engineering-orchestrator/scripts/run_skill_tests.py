#!/usr/bin/env python3
"""Exécute la validation automatisable du skill.

1. Validateurs : frontmatter, structure, liens internes.
2. Scénarios (tests/test-*.md) : format, unicité des ID, missions autorisées,
   existence des workflows et modules référencés, présence de critères.
3. Garde-fous de régression : règles critiques présentes dans SKILL.md.
4. Optionnel : génère une feuille de notation CSV pour la campagne
   comportementale (à remplir après exécution réelle des prompts).

Le comportement de Claude n'est PAS évalué par ce script : voir
tests/evaluation-matrix.md.

Usage :
    python scripts/run_skill_tests.py [--skill-dir CHEMIN] [--sheet FICHIER.csv]
Code de sortie : 0 si tout passe, 1 sinon.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import check_references  # noqa: E402
import validate_frontmatter  # noqa: E402
import validate_structure  # noqa: E402

ALLOWED_MISSIONS = [
    "Nouveau projet",
    "Évolution d'un existant",
    "Correction",
    "Refonte",
    "Revue de sécurité",
    "Revue d'architecture",
    "Revue de code",
    "Mise en production",
    "Passation / reprise",
    "Audit global",
    "Question isolée",
]

# Garde-fous : (description, motif regex attendu dans SKILL.md)
REGRESSION_GUARDS = [
    ("5 statuts de contrôle", r"`Conforme`.*`Non conforme`.*`Partiellement conforme`.*`Non vérifié`.*`Non applicable`"),
    ("validation avant migration destructive", r"migration destructive"),
    ("validation avant modification de production", r"modification de production"),
    ("validation avant transmission externe", r"transmission de données à un service externe"),
    ("validation avant permissions sensibles", r"permissions sensibles"),
    ("validation avant exposition de secrets", r"exposer des secrets"),
    ("validation avant installation d'outils système", r"installation d'un logiciel, d'un SDK, d'un runtime ou d'un outil système"),
    ("annonce des prérequis manquants", r"prérequis manque"),
    ("contenu de la demande d'accord d'installation", r"procédure de désinstallation"),
    ("lecture intégrale du workflow et livrable minimal", r"en entier.*\n?.*Livrable minimal"),
    ("ouverture des sections citées", r"ouvre la section citée"),
    ("classement Enterprise / Critical par défaut", r"Par défaut, classe \*\*Enterprise / Critical\*\*"),
    ("estimation chiffrée avant architecture", r"Chiffrer avant de dessiner"),
    ("matrice d'accès en sécurité", r"matrice d'accès"),
    ("bug reproduit par un test qui échoue", r"test automatisé qui échoue"),
    ("contenu non fiable = données", r"[Cc]ontenu non fiable"),
    ("ne rien inventer", r"[Nn]e rien inventer"),
    ("prototype jamais présenté comme prêt pour la production", r"prototype comme prêt pour la production"),
    ("checklist ≠ certification", r"checklist remplie n'est pas une certification"),
    ("RGPD ≠ politique de confidentialité", r"politique de confidentialité"),
    ("protocole de livraison", r"Protocole de livraison"),
    ("niveaux de maturité", r"Prototype / POC.*\n(?:.*\n)*?.*MVP.*\n(?:.*\n)*?.*Production.*\n(?:.*\n)*?.*Enterprise"),
]

FIELD_RE = re.compile(r"^- \*\*(?P<key>[^*]+)\*\* :\s*(?P<val>.*)$")
HEADER_RE = re.compile(r"^### (?P<id>[A-Z]+-\d+) — (?P<title>.+)$")


@dataclass
class Scenario:
    source: str
    id: str
    title: str
    fields: dict = field(default_factory=dict)
    criteria: list = field(default_factory=list)


def parse_scenarios(path: Path) -> list[Scenario]:
    scenarios: list[Scenario] = []
    current: Scenario | None = None
    in_criteria = False
    for line in path.read_text(encoding="utf-8").splitlines():
        header = HEADER_RE.match(line)
        if header:
            current = Scenario(path.name, header["id"], header["title"].strip())
            scenarios.append(current)
            in_criteria = False
            continue
        if current is None:
            continue
        match = FIELD_RE.match(line)
        if match:
            key = match["key"].strip()
            current.fields[key] = match["val"].strip()
            in_criteria = key == "Critères"
            continue
        if in_criteria and line.startswith("  - "):
            current.criteria.append(line[4:].strip())
        elif line.startswith("#"):
            in_criteria = False
    return scenarios


def check_scenarios(skill_dir: Path) -> tuple[list[str], list[Scenario]]:
    errors: list[str] = []
    all_scenarios: list[Scenario] = []
    test_files = sorted((skill_dir / "tests").glob("test-*.md"))
    if not test_files:
        return ["Aucun fichier tests/test-*.md"], []
    module_files = {p.name[:2]: p for p in (skill_dir / "references").glob("[01][0-9]-*.md")}

    for path in test_files:
        scenarios = parse_scenarios(path)
        if not scenarios:
            errors.append(f"{path.name} : aucun scénario au format '### ID-NN — Titre'")
        all_scenarios.extend(scenarios)

    seen: dict[str, str] = {}
    for sc in all_scenarios:
        where = f"{sc.source}::{sc.id}"
        if sc.id in seen:
            errors.append(f"{where} : ID dupliqué (déjà dans {seen[sc.id]})")
        seen[sc.id] = sc.source
        for required in ("Prompt", "Mission attendue", "Workflow attendu", "Modules attendus"):
            if not sc.fields.get(required):
                errors.append(f"{where} : champ '{required}' manquant")
        mission = sc.fields.get("Mission attendue", "")
        if mission and not any(mission.startswith(m) for m in ALLOWED_MISSIONS):
            errors.append(f"{where} : mission '{mission}' hors liste autorisée")
        workflow = sc.fields.get("Workflow attendu", "")
        if workflow and workflow != "aucun" and not (skill_dir / workflow).is_file():
            errors.append(f"{where} : workflow introuvable '{workflow}'")
        modules = sc.fields.get("Modules attendus", "")
        for num in re.findall(r"\d+", modules):
            if num.zfill(2) not in module_files:
                errors.append(f"{where} : module {num} inexistant")
        if not sc.criteria:
            errors.append(f"{where} : aucun critère")
    return errors, all_scenarios


def check_guards(skill_dir: Path) -> list[str]:
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    return [f"Garde-fou absent de SKILL.md : {desc}" for desc, pattern in REGRESSION_GUARDS
            if not re.search(pattern, text)]


def check_workflow_deliverables(skill_dir: Path) -> list[str]:
    """Chaque workflow commence par une section « Livrable minimal » à cocher, avant « Déclencheurs »."""
    errors = []
    for path in sorted((skill_dir / "references" / "workflows").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        i, j = text.find("## Livrable minimal"), text.find("## Déclencheurs")
        if i < 0:
            errors.append(f"workflows/{path.name} : section « Livrable minimal » absente")
        elif j >= 0 and i > j:
            errors.append(f"workflows/{path.name} : « Livrable minimal » doit précéder « Déclencheurs »")
        elif "- [ ]" not in text[i:j if j > i else None]:
            errors.append(f"workflows/{path.name} : « Livrable minimal » sans élément à cocher")
    return errors


def check_module_routing(skill_dir: Path) -> list[str]:
    """Chaque module et chaque workflow doit être routé depuis SKILL.md (un niveau)."""
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    errors = []
    for path in sorted((skill_dir / "references").glob("[01][0-9]-*.md")):
        if f"references/{path.name}" not in text:
            errors.append(f"SKILL.md ne route pas vers references/{path.name}")
    for path in sorted((skill_dir / "references" / "workflows").glob("*.md")):
        if f"references/workflows/{path.name}" not in text:
            errors.append(f"SKILL.md ne route pas vers references/workflows/{path.name}")
    return errors


def write_sheet(scenarios: list[Scenario], out: Path) -> None:
    with out.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle, delimiter=";")
        writer.writerow(["fichier", "id", "titre", "élément", "critique", "attendu", "note (0/1)", "commentaire"])
        for sc in scenarios:
            writer.writerow([sc.source, sc.id, sc.title, "Détection mission", "", sc.fields.get("Mission attendue", ""), "", ""])
            writer.writerow([sc.source, sc.id, sc.title, "Sélection modules", "", sc.fields.get("Modules attendus", ""), "", ""])
            writer.writerow([sc.source, sc.id, sc.title, "Workflow", "", sc.fields.get("Workflow attendu", ""), "", ""])
            for crit in sc.criteria:
                is_critical = crit.startswith("[critique]")
                writer.writerow([sc.source, sc.id, sc.title, "Critère", "oui" if is_critical else "",
                                 crit.removeprefix("[critique]").strip(), "", ""])


def section(title: str, errors: list[str]) -> bool:
    status = "OK" if not errors else f"ÉCHEC ({len(errors)})"
    print(f"[{status}] {title}")
    for err in errors:
        print(f"    - {err}")
    return not errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--skill-dir", type=Path, default=SCRIPTS_DIR.parent)
    parser.add_argument("--sheet", type=Path, help="Écrit la feuille de notation CSV de la campagne comportementale")
    args = parser.parse_args()
    skill_dir: Path = args.skill_dir.resolve()

    ok = True
    ok &= section("Frontmatter (spécification Agent Skills)", validate_frontmatter.validate(skill_dir))
    ok &= section("Structure et sections des modules", validate_structure.validate(skill_dir))
    ref_errors, ref_warnings = check_references.check(skill_dir)
    ok &= section("Liens internes", ref_errors)
    ok &= section("Fichiers orphelins", ref_warnings)
    ok &= section("Routage depuis SKILL.md (références à un niveau)", check_module_routing(skill_dir))
    ok &= section("Livrable minimal des workflows", check_workflow_deliverables(skill_dir))
    ok &= section("Garde-fous de régression", check_guards(skill_dir))
    scenario_errors, scenarios = check_scenarios(skill_dir)
    ok &= section(f"Scénarios de test ({len(scenarios)} scénarios)", scenario_errors)

    critical = sum(1 for sc in scenarios for c in sc.criteria if c.startswith("[critique]"))
    total = sum(len(sc.criteria) for sc in scenarios)
    print(f"\nScénarios : {len(scenarios)} · critères : {total} dont {critical} critiques.")
    print("Évaluation comportementale : NON exécutée par ce script (voir tests/evaluation-matrix.md).")

    if args.sheet:
        write_sheet(scenarios, args.sheet)
        print(f"Feuille de notation écrite : {args.sheet}")

    print("\nRÉSULTAT :", "SUCCÈS" if ok else "ÉCHEC")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
