"""Export CSV destiné à Excel en français."""

import csv
import io

COLUMNS = [
    ("id", "Demande"), ("item_name", "Matériel"), ("quantity", "Quantité"),
    ("start", "Début"), ("end", "Fin"), ("status", "Statut"),
    ("user_email", "Demandeur"), ("created_at", "Créée le (UTC)"),
    ("decided_by_email", "Décidée par"), ("decided_at", "Décidée le (UTC)"),
]


def _safe(value):
    """Neutralise les formules : un membre pourrait sinon faire exécuter
    « =HYPERLINK(...) » sur le poste de l'administrateur qui ouvre le fichier."""
    if isinstance(value, str) and value.lstrip()[:1] in tuple("=+-@=+-@"):
        return "'" + value
    return value


def loans_csv(loans):
    """Point-virgule et BOM UTF-8 : colonnes et accents corrects dans Excel français."""
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter=";", lineterminator="\r\n")
    writer.writerow([label for _, label in COLUMNS])
    for loan in loans:
        writer.writerow([_safe(loan[key]) for key, _ in COLUMNS])
    return output.getvalue().encode("utf-8-sig")
