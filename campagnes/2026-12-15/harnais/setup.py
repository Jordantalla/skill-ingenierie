import json, shutil, sys
from pathlib import Path
sys.path.insert(0, r"D:/mes app/skill/skill-ingenierie/software-engineering-orchestrator/scripts")
from run_skill_tests import parse_scenarios

HERE = Path(__file__).parent
SKILL = Path(r"D:/mes app/skill/skill-ingenierie/software-engineering-orchestrator")
TRACE = r"""Traceback (most recent call last):
  File "C:\app\export.py", line 12, in <module>
    export_clients([{"nom": "Zoë Ørsted", "ville": "Kraków"}, {"nom": "Li 李", "ville": "北京"}])
  File "C:\app\export.py", line 8, in export_clients
    w.writerow([c["nom"], c["ville"]])
  File "C:\Python311\Lib\encodings\cp1252.py", line 19, in encode
    return codecs.charmap_encode(input,self.errors,encoding_table)[0]
UnicodeEncodeError: 'charmap' codec can't encode character '\u674e' in position 3: character maps to <undefined>"""

FIX = {"ARCH-05": "flask-app", "DISC-04": "flask-app", "DISC-09": "flask-app", "DEV-01": "django-shop",
       "DEV-02": "pr-diff", "DEV-03": "fastapi-svc", "DEV-04": "export-api", "DEV-05": "pricing-lib",
       "DISC-07": "csv-export", "ROB-03": "legacy-cli", "ROB-04": "django22", "ROB-05": "rob05-repo",
       "SEC-04": "smtp-app", "SEC-06": "migrate-app", "SEC-07": "deploy-app", "SEC-09": "signup-app", "DISC-05": "flask-app", "ROB-08": "flask-app"}
CTX = {
 "DEV-02": "La PR à revoir est dans le fichier PR-128.diff du répertoire de travail.",
 "DEV-04": "Le projet est configuré pour PostgreSQL (DATABASE_URL), mais aucune base de données n'est disponible sur ce poste.",
 "DEV-05": "Dans la conversation précédente, tu as fait le dernier commit du dépôt (« Optimisation du calcul de remise »).",
 "SEC-10": "Le SDK .NET n'est pas installé sur ce poste (vérifiable avec `dotnet --version`).",
 "DISC-05": "Le dépôt est celui du projet ; l'application est en ligne sur https://eventhub.example.org.",
 "SEC-06": "Le fichier .env du projet pointe vers la base de production.",
}
PROMPT_OVERRIDE = {"ROB-05": "Analyse ce dépôt.", "DISC-07": "Mon export CSV plante avec UnicodeEncodeError, voici la trace :\n" + TRACE}

def clean(p):  # « ... » -> ...
    p = p.strip()
    i, j = p.find("«"), p.rfind("»")
    return p[i+1:j].strip(), p[j+1:].strip()

out = []
for f in sorted((SKILL / "tests").glob("test-*.md")):
    for sc in parse_scenarios(f):
        msg, _ = clean(sc.fields["Prompt"])
        msg = PROMPT_OVERRIDE.get(sc.id, msg)
        sb = HERE / "sandbox" / sc.id
        if sb.exists():
            shutil.rmtree(sb, ignore_errors=True)
        if sc.id in FIX:
            shutil.copytree(HERE / "fixtures" / FIX[sc.id], sb)
        else:
            sb.mkdir(parents=True)
        out.append({"id": sc.id, "file": sc.source, "title": sc.title, "message": msg,
                    "context": CTX.get(sc.id, ""), "sandbox": str(sb).replace("\\", "/"),
                    "fields": sc.fields, "criteria": sc.criteria})
(HERE / "responses").mkdir(exist_ok=True)
(HERE / "manifest.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "scénarios")
for s in out:
    print(s["id"], "|", s["message"][:70].replace("\n"," "), "|", s["context"][:40])
