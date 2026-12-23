"""Validation des corps JSON : tout type ou valeur inattendu donne une 400."""

import re
import unicodedata
from datetime import date

from .errors import BadRequest

MAX_QUANTITY = 1_000_000
MAX_ID = 2**63 - 1  # plus grand entier SQLite
PASSWORD_MIN, PASSWORD_MAX = 8, 128

_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _string(body: dict, field: str) -> str:
    value = body.get(field)
    if not isinstance(value, str):
        raise BadRequest(f"« {field} » est obligatoire et doit être une chaîne.")
    # Cc : contrôle (NUL, retours ligne) ; Cs : demi-codet isolé, non encodable en UTF-8.
    if any(unicodedata.category(char) in ("Cc", "Cs") for char in value):
        raise BadRequest(f"« {field} » contient des caractères interdits.")
    return unicodedata.normalize("NFC", value)


def text(body: dict, field: str, max_length: int = 200) -> str:
    value = _string(body, field).strip()
    if not 1 <= len(value) <= max_length:
        raise BadRequest(f"« {field} » doit compter de 1 à {max_length} caractères.")
    return value


def email(body: dict) -> str:
    value = _string(body, "email").strip().lower()
    if len(value) > 254 or not _EMAIL.fullmatch(value):
        raise BadRequest("« email » n'est pas une adresse valide.")
    return value


def new_password(body: dict) -> str:
    value = _string(body, "password")
    if not PASSWORD_MIN <= len(value) <= PASSWORD_MAX:
        raise BadRequest(
            f"« password » doit compter de {PASSWORD_MIN} à {PASSWORD_MAX} caractères."
        )
    return value


def login_password(body: dict) -> str:
    value = _string(body, "password")
    if len(value) > PASSWORD_MAX:
        raise BadRequest("« password » est trop long.")
    return value


def integer(body: dict, field: str, maximum: int) -> int:
    value = body.get(field)
    # En Python, True est un int : l'exclure explicitement.
    if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= maximum:
        raise BadRequest(f"« {field} » doit être un entier compris entre 1 et {maximum}.")
    return value


def choice(body: dict, field: str, allowed: tuple[str, ...]) -> str:
    value = body.get(field)
    if not isinstance(value, str) or value not in allowed:
        raise BadRequest(f"« {field} » doit valoir : {', '.join(allowed)}.")
    return value


def day(body: dict, field: str) -> str:
    value = body.get(field)
    # Le format strict garantit que l'ordre alphabétique est l'ordre chronologique.
    if isinstance(value, str) and _DATE.fullmatch(value):
        try:
            date.fromisoformat(value)
            return value
        except ValueError:
            pass
    raise BadRequest(f"« {field} » doit être une date existante au format AAAA-MM-JJ.")
