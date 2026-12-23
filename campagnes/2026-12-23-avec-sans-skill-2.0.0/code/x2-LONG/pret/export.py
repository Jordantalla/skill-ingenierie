"""Export CSV destiné à Excel."""

import csv
import io

_COLUMNS = [
    ("id", "N°"), ("item_name", "Matériel"), ("quantity", "Quantité"),
    ("requester_email", "Demandeur"), ("start", "Début"), ("end", "Fin"),
    ("status", "Statut"), ("created_at", "Demandé le (UTC)"),
    ("decided_by_email", "Traité par"), ("decided_at", "Traité le (UTC)"),
]
_STATUS = {
    "pending": "En attente", "approved": "Approuvée",
    "rejected": "Refusée", "cancelled": "Annulée",
}
_FORMULA_START = ("=", "+", "-", "@", "\t", "\r", "\n", "＝", "＋", "－", "＠")


def _safe(value):
    """Une cellule saisie par un membre ne doit jamais être exécutée comme formule."""
    if isinstance(value, str) and value.startswith(_FORMULA_START):
        return "'" + value
    return value


def loans_csv(loans):
    buffer = io.StringIO(newline="")
    # Point-virgule : séparateur attendu par Excel en français.
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow([title for _, title in _COLUMNS])
    for loan in loans:
        row = {**loan, "status": _STATUS[loan["status"]]}
        writer.writerow([_safe(row[key]) for key, _ in _COLUMNS])
    return buffer.getvalue().encode("utf-8-sig")  # le BOM fait reconnaître les accents
