#!/usr/bin/env python3
"""Contrôle les liens internes Markdown du skill.

- Chaque lien relatif [texte](chemin.md) ou [texte](chemin.md#ancre) doit pointer
  vers un fichier existant ; l'ancre, si présente, doit correspondre à un titre.
- Signale les fichiers de references/ et assets/templates/ qu'aucun document ne
  référence (orphelins), car Claude ne les découvrirait jamais.

Usage : python scripts/check_references.py [chemin_du_skill]
Code de sortie : 0 si aucun lien cassé, 1 sinon. Les orphelins sont des avertissements.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def slugify(title: str) -> str:
    """Approximation de la génération d'ancres GitHub."""
    title = unicodedata.normalize("NFC", title.strip().lower())
    title = re.sub(r"[^\w\- ]", "", title)
    return title.replace(" ", "-")


def anchors_of(path: Path) -> set[str]:
    text = CODE_FENCE_RE.sub("", path.read_text(encoding="utf-8"))
    return {slugify(line.lstrip("#")) for line in text.splitlines() if line.startswith("#")}


def iter_links(path: Path):
    text = path.read_text(encoding="utf-8")
    text = CODE_FENCE_RE.sub("", text)
    text = INLINE_CODE_RE.sub("", text)
    for match in LINK_RE.finditer(text):
        yield match.group(1)


def check(skill_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    referenced: set[Path] = set()
    md_files = sorted(skill_dir.rglob("*.md"))
    for md in md_files:
        for target in iter_links(md):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                if target.startswith("#") and slugify(target[1:]) not in anchors_of(md):
                    errors.append(f"{md.relative_to(skill_dir)} : ancre locale introuvable '{target}'")
                continue
            file_part, _, anchor = target.partition("#")
            dest = (md.parent / file_part).resolve()
            if not dest.exists():
                errors.append(f"{md.relative_to(skill_dir)} : lien cassé -> {target}")
                continue
            referenced.add(dest)
            if anchor and dest.suffix == ".md" and slugify(anchor) not in anchors_of(dest):
                errors.append(f"{md.relative_to(skill_dir)} : ancre '{anchor}' absente de {file_part}")

    warnings: list[str] = []
    for folder in ("references", "assets/templates"):
        for md in sorted((skill_dir / folder).rglob("*.md")):
            if md.resolve() not in referenced:
                warnings.append(f"Orphelin (jamais référencé) : {md.relative_to(skill_dir)}")
    return errors, warnings


def main(argv: list[str]) -> int:
    skill_dir = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errors, warnings = check(skill_dir)
    for warn in warnings:
        print(f"[AVERTISSEMENT] {warn}")
    if errors:
        print(f"[ÉCHEC] {len(errors)} lien(s) interne(s) invalide(s) :")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("[OK] Tous les liens internes sont valides.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
