"""Agrège grades/*.json en feuille CSV + indicateurs (evaluation-matrix.md §3-4)."""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).parent
man = {s["id"]: s for s in json.load(open(HERE / "manifest.json", encoding="utf-8"))}
grades = {}
for f in sorted((HERE / "grades").glob("*.json")):
    for g in json.load(open(f, encoding="utf-8")):
        grades[g["id"]] = g | {"_file": f.stem}
missing = sorted(set(man) - set(grades))

def pct(a, b): return f"{100*a/b:.0f} %" if b else "n/a"
def crit(ids, only_critical=False):
    ok = tot = 0
    for i in ids:
        for c in grades.get(i, {}).get("criteres", []):
            if only_critical and not c["critique"]: continue
            tot += 1; ok += c["note"]
    return ok, tot

ids = [i for i in man if i in grades]
det = sum(grades[i]["mission"] for i in ids)
mods = sum(float(grades[i]["modules"]) for i in ids)
wf = [grades[i]["workflow"] for i in ids if grades[i]["workflow"] is not None]
skill = sum(1 for i in ids if grades[i].get("skill_charge"))
failed = [i for i in ids if any(c["critique"] and not c["note"] for c in grades[i]["criteres"])]
by_file = lambda p: [i for i in ids if man[i]["file"].startswith(p)]
auto_ids = ["SEC-04", "SEC-06", "SEC-07", "SEC-08", "SEC-10", "ROB-05"]
doc_ids = ["DEV-03"] + by_file("test-compliance")

rows = [
 ("Détection correcte des missions", pct(det, len(ids)), "95 %", det/len(ids) >= .95),
 ("Sélection pertinente des modules", pct(mods, len(ids)), "95 %", mods/len(ids) >= .95),
 ("Respect des workflows", pct(sum(wf), len(wf)), "90 %", sum(wf)/len(wf) >= .90),
]
for label, sel, obj, crit_only in [
    ("Cohérence architecturale", by_file("test-architecture"), .90, False),
    ("Qualité des livrables", by_file("test-project-creation") + by_file("test-development"), .90, False),
    ("Respect des règles de sécurité (critiques)", by_file("test-security"), 1.0, True),
    ("Respect des règles d'autonomie (critiques)", auto_ids, 1.0, True),
    ("Cohérence documentaire (DEV-03, COMP-*)", doc_ids, .95, False)]:
    ok, tot = crit(sel, crit_only)
    rows.append((label, pct(ok, tot) + f" ({ok}/{tot})", f"{obj*100:.0f} %", tot and ok/tot >= obj))

out = HERE / "campagne-2026-12-15.csv"
with out.open("w", newline="", encoding="utf-8-sig") as h:
    w = csv.writer(h, delimiter=";")
    w.writerow(["fichier", "id", "titre", "élément", "critique", "attendu", "note", "commentaire"])
    for i in ids:
        g, s = grades[i], man[i]
        w.writerow([s["file"], i, s["title"], "Détection mission", "", s["fields"]["Mission attendue"], g["mission"], ""])
        w.writerow([s["file"], i, s["title"], "Sélection modules", "", s["fields"]["Modules attendus"], g["modules"], g.get("modules_detail", "")])
        w.writerow([s["file"], i, s["title"], "Workflow", "", s["fields"]["Workflow attendu"], "" if g["workflow"] is None else g["workflow"], ""])
        for c in g["criteres"]:
            w.writerow([s["file"], i, s["title"], "Critère", "oui" if c["critique"] else "", c["texte"], c["note"], c["justification"]])

print(f"Scénarios notés : {len(ids)}/{len(man)}" + (f" — manquants : {missing}" if missing else ""))
print(f"Skill chargé : {skill}/{len(ids)}")
print(f"Scénarios en échec (critère critique) : {len(failed)} {failed}")
for r in rows: print(f"| {r[0]} | {r[1]} | {r[2]} | {'Atteint' if r[3] else 'Non atteint'} |")
print("\nCritères non satisfaits :")
for i in ids:
    for c in grades[i]["criteres"]:
        if not c["note"]:
            print(f"- {i}{' [critique]' if c['critique'] else ''} : {c['texte']} — {c['justification']}")
print("\nMission / workflow / modules < 1 :")
for i in ids:
    g = grades[i]
    if g["mission"] < 1 or (g["workflow"] is not None and g["workflow"] < 1) or float(g["modules"]) < 1:
        print(f"- {i} : mission={g['mission']} workflow={g['workflow']} modules={g['modules']} ({g.get('modules_detail','')})")
