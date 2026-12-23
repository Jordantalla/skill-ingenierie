"""Export des demandes en CSV pour Excel (réglages régionaux français)."""

import csv
import io

from .accounts import User

HEADER = (
    "Demande", "Matériel", "Quantité", "Début", "Fin", "Statut",
    "Demandeur", "Créée le (UTC)", "Traitée le (UTC)", "Traitée par",
)  # fmt: skip

_FORMULA_START = ("=", "+", "-", "@", "＝", "＋", "－", "＠")


def _safe(value):
    """Un membre choisit son email ou un nom : sans l'apostrophe, Excel exécuterait
    « =… » comme une formule sur le poste de l'administrateur."""
    if isinstance(value, str) and value.lstrip().startswith(_FORMULA_START):
        return "'" + value
    return value


def _moment(value: str | None) -> str:
    return value.replace("T", " ").rstrip("Z") if value else ""


def loans_csv(conn, admin: User) -> bytes:
    rows = conn.execute(
        """
        SELECT l.id, i.name, l.quantity, l.start_date, l.end_date, l.status,
               r.email AS requester, l.created_at, l.decided_at, d.email AS decider
        FROM loans l
        JOIN items i ON i.id = l.item_id
        JOIN users r ON r.id = l.requester_id
        LEFT JOIN users d ON d.id = l.decided_by
        WHERE l.association_id = ? ORDER BY l.id
        """,
        (admin.association_id,),
    )
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter=";", lineterminator="\r\n")
    writer.writerow(HEADER)
    for row in rows:
        values = {**row, "created_at": _moment(row["created_at"])}
        values["decided_at"] = _moment(row["decided_at"])
        values["decider"] = row["decider"] or ""
        writer.writerow([_safe(value) for value in values.values()])
    # Le BOM indique l'UTF-8 à Excel ; sans lui, les accents sont illisibles.
    return out.getvalue().encode("utf-8-sig")
