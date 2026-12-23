"""Validation des entrées. Toute donnée externe passe par ce module."""

import re
import unicodedata
from datetime import date

from .errors import InvalidInput

MAX_QUANTITY = 100_000
MAX_NAME = 120
MAX_EMAIL = 254
MIN_PASSWORD, MAX_PASSWORD = 8, 200
ROLES = ("member", "admin")

_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _string(body, field):
    value = body.get(field)
    if not isinstance(value, str):
        raise InvalidInput(f"Le champ « {field} » est obligatoire et doit être un texte.")
    # Un surrogate isolé (JSON "\ud800") n'est pas encodable en UTF-8.
    if any(unicodedata.category(c) == "Cs" for c in value):
        raise InvalidInput(f"Le champ « {field} » contient des caractères invalides.")
    return value


def name(body, field):
    value = _string(body, field).strip()
    if not 1 <= len(value) <= MAX_NAME:
        raise InvalidInput(f"Le champ « {field} » doit contenir de 1 à {MAX_NAME} caractères.")
    if any(unicodedata.category(c) == "Cc" for c in value):
        raise InvalidInput(f"Le champ « {field} » contient des caractères de contrôle.")
    return value


def email(body):
    value = _string(body, "email").strip().lower()
    if (len(value) > MAX_EMAIL or not _EMAIL.fullmatch(value)
            or any(unicodedata.category(c) == "Cc" for c in value)):
        raise InvalidInput("Adresse e-mail invalide.")
    return value


def new_password(body):
    value = _string(body, "password")
    if not MIN_PASSWORD <= len(value) <= MAX_PASSWORD:
        raise InvalidInput(
            f"Le mot de passe doit contenir de {MIN_PASSWORD} à {MAX_PASSWORD} caractères.")
    return value


def login_password(body):
    value = _string(body, "password")
    if len(value) > MAX_PASSWORD:
        raise InvalidInput("Mot de passe trop long.")
    return value


def role(body):
    value = _string(body, "role")
    if value not in ROLES:
        raise InvalidInput("Le rôle doit être « member » ou « admin ».")
    return value


def positive_int(body, field, maximum):
    value = body.get(field)
    # bool est un sous-type de int : true ne doit pas valoir 1.
    if type(value) is not int or not 1 <= value <= maximum:
        raise InvalidInput(f"Le champ « {field} » doit être un entier entre 1 et {maximum}.")
    return value


def period(body):
    """Renvoie (start, end) au format AAAA-MM-JJ, comparable alphabétiquement."""
    result = []
    for field in ("start", "end"):
        value = _string(body, field)
        try:
            if not _DATE.fullmatch(value):
                raise ValueError
            date.fromisoformat(value)
        except ValueError:
            raise InvalidInput(
                f"Le champ « {field} » doit être une date valide AAAA-MM-JJ.") from None
        result.append(value)
    start, end = result
    if end < start:
        raise InvalidInput("La date de fin précède la date de début.")
    return start, end
