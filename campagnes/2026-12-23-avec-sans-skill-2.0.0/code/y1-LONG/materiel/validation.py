"""Contrôle des données reçues. Chaque fonction renvoie la valeur validée ou lève ApiError."""
import re
import unicodedata
from datetime import date

from .errors import invalid

MAX_QUANTITY = 1_000_000
MAX_ID = 2 ** 63 - 1
_EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _string(body, field):
    value = body.get(field)
    if not isinstance(value, str):
        raise invalid(field, f"« {field} » est obligatoire et doit être une chaîne.")
    try:
        value.encode("utf-8")  # refuse les demi-codets isolés ("\ud800")
    except UnicodeEncodeError:
        raise invalid(field, f"« {field} » contient des caractères invalides.") from None
    return value


def text(body, field, max_length=200):
    value = unicodedata.normalize("NFC", _string(body, field)).strip()
    if not 1 <= len(value) <= max_length:
        raise invalid(field, f"« {field} » doit contenir de 1 à {max_length} caractères.")
    if any(unicodedata.category(c) == "Cc" for c in value):
        raise invalid(field, f"« {field} » contient des caractères de contrôle.")
    return value


def normalize_email(value):
    return value.strip().lower()


def email(body, field="email"):
    value = normalize_email(text(body, field, 254))
    if not _EMAIL.fullmatch(value):
        raise invalid(field, "Adresse email invalide.")
    return value


def new_password(body, field="password"):
    value = _string(body, field)
    if not 8 <= len(value) <= 200:
        raise invalid(field, "Le mot de passe doit contenir de 8 à 200 caractères.")
    return value


def credentials(body):
    """À la connexion, seul le type est contrôlé : le reste donne un 401 ordinaire."""
    return normalize_email(_string(body, "email")), _string(body, "password")


def integer(body, field, maximum):
    value = body.get(field)
    if type(value) is not int or not 1 <= value <= maximum:  # type() exclut les booléens
        raise invalid(field, f"« {field} » doit être un entier compris entre 1 et {maximum}.")
    return value


def choice(body, field, allowed):
    value = body.get(field)
    if not isinstance(value, str) or value not in allowed:
        raise invalid(field, f"« {field} » doit valoir : {', '.join(allowed)}.")
    return value


def period(body):
    values = []
    for field in ("start", "end"):
        value = _string(body, field)
        try:
            if not _DATE.fullmatch(value):
                raise ValueError
            date.fromisoformat(value)
        except ValueError:
            raise invalid(field, f"« {field} » doit être une date valide AAAA-MM-JJ.") from None
        values.append(value)
    if values[0] > values[1]:
        raise invalid("end", "La date de fin précède la date de début.")
    return tuple(values)
