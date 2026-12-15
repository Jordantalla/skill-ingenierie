#!/usr/bin/env python3
"""Valide le frontmatter YAML de SKILL.md selon la spécification Agent Skills.

Usage : python scripts/validate_frontmatter.py [chemin_du_skill]
Code de sortie : 0 si valide, 1 sinon.

Bibliothèque standard uniquement : le frontmatter est analysé par un parseur
minimal qui couvre le sous-ensemble YAML utilisé par la spécification
(clés scalaires et un niveau de mapping pour `metadata`).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
MAX_BODY_LINES = 500


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Retourne (frontmatter, corps). Lève ValueError si absent ou mal formé."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md doit commencer par une ligne '---'.")
    try:
        end = next(i for i, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration as exc:
        raise ValueError("Frontmatter non fermé (ligne '---' manquante).") from exc

    data: dict = {}
    current_map: str | None = None
    for lineno, raw in enumerate(lines[1:end], start=2):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith((" ", "\t")):
            if current_map is None:
                raise ValueError(f"Ligne {lineno} : indentation inattendue.")
            key, sep, val = raw.strip().partition(":")
            if not sep:
                raise ValueError(f"Ligne {lineno} : paire clé/valeur attendue.")
            data[current_map][key.strip()] = _unquote(val)
            continue
        key, sep, val = raw.partition(":")
        if not sep:
            raise ValueError(f"Ligne {lineno} : paire clé/valeur attendue.")
        key = key.strip()
        if key in data:
            raise ValueError(f"Ligne {lineno} : clé dupliquée '{key}'.")
        if val.strip() == "":
            data[key] = {}
            current_map = key
        else:
            data[key] = _unquote(val)
            current_map = None
    body = "\n".join(lines[end + 1:])
    return data, body


def validate(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"Fichier introuvable : {skill_md}"]
    try:
        fm, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        return [str(exc)]

    unknown = set(fm) - ALLOWED_KEYS
    if unknown:
        errors.append(f"Clés non prévues par la spécification : {sorted(unknown)}")

    name = fm.get("name")
    if not isinstance(name, str) or not name:
        errors.append("'name' est obligatoire.")
    else:
        if len(name) > 64:
            errors.append(f"'name' dépasse 64 caractères ({len(name)}).")
        if not NAME_RE.match(name):
            errors.append("'name' : minuscules, chiffres et tirets simples uniquement, sans tiret initial/final.")
        if name != skill_dir.resolve().name:
            errors.append(f"'name' ({name}) doit correspondre au nom du répertoire ({skill_dir.resolve().name}).")

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("'description' est obligatoire et non vide.")
    elif len(desc) > 1024:
        errors.append(f"'description' dépasse 1024 caractères ({len(desc)}).")

    compat = fm.get("compatibility")
    if compat is not None and (not isinstance(compat, str) or not 1 <= len(compat) <= 500):
        errors.append("'compatibility' doit faire entre 1 et 500 caractères.")

    meta = fm.get("metadata")
    if meta is not None and not isinstance(meta, dict):
        errors.append("'metadata' doit être un mapping clé/valeur.")

    tools = fm.get("allowed-tools")
    if tools is not None and not isinstance(tools, str):
        errors.append("'allowed-tools' doit être une chaîne séparée par des espaces.")

    total_lines = len(skill_md.read_text(encoding="utf-8").splitlines())
    if total_lines > MAX_BODY_LINES:
        errors.append(f"SKILL.md fait {total_lines} lignes (recommandation : < {MAX_BODY_LINES}).")
    if not body.strip():
        errors.append("Le corps de SKILL.md est vide.")
    return errors


def main(argv: list[str]) -> int:
    skill_dir = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errors = validate(skill_dir)
    if errors:
        print("[ÉCHEC] Frontmatter invalide :")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("[OK] Frontmatter conforme à la spécification Agent Skills.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
