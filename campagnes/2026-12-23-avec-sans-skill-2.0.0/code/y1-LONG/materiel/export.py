"""Export CSV destiné à Excel en français : UTF-8 avec BOM, séparateur « ; »."""
import csv
import io

from . import loans

_COLUMNS = [
    ("N°", "id"), ("Demandeur", "requester_email"), ("Matériel", "item_name"),
    ("Quantité", "quantity"), ("Début", "start"), ("Fin", "end"), ("Statut", "status"),
    ("Créée le", "created_at"), ("Décidée par", "decided_by_email"),
    ("Décidée le", "decided_at"), ("Annulée le", "cancelled_at"),
]
_FORMULA_PREFIXES = ("=", "+", "-", "@", "＝", "＋", "－", "＠")


def safe_cell(value):
    """Neutralise les textes qu'Excel exécuterait comme une formule."""
    if isinstance(value, str) and value.lstrip().startswith(_FORMULA_PREFIXES):
        return "'" + value
    return value


def loans_csv(conn, admin):
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter=";", lineterminator="\r\n")
    writer.writerow([title for title, _ in _COLUMNS])
    for row in loans.list_association(conn, admin.association_id):
        writer.writerow([safe_cell(row[key]) for _, key in _COLUMNS])
    return out.getvalue().encode("utf-8-sig")
