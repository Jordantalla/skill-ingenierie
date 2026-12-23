"""Contrôle des données reçues. Toute valeur refusée donne une erreur 400."""

import re
import unicodedata
from datetime import date

from .errors import invalid

MAX_QUANTITY = 1_000_000
MIN_PASSWORD, MAX_PASSWORD = 8, 256
_EMAIL = re.compile(r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9-]+(\.[a-z0-9-]+)+")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _string(data, field):
    value = data.get(field)
    if not isinstance(value, str):
        raise invalid(f"Le champ « {field} » est obligatoire et doit être un texte.")
    return value


def text(data, field, maximum=200):
    value = _string(data, field).strip()
    if not 1 <= len(value) <= maximum:
        raise invalid(f"Le champ « {field} » doit contenir de 1 à {maximum} caractères.")
    # Cc : caractères de contrôle ; Cs : demi-codets, impossibles à stocker.
    if any(unicodedata.category(char) in ("Cc", "Cs") for char in value):
        raise invalid(f"Le champ « {field} » contient des caractères interdits.")
    return value


def email(data):
    value = _string(data, "email").strip().lower()
    if len(value) > 254 or not _EMAIL.fullmatch(value):
        raise invalid("Le champ « email » n'est pas une adresse valide.")
    return value


def password(data):
    """Mot de passe présenté à la connexion : seules les bornes techniques comptent."""
    value = _string(data, "password")
    if len(value) > MAX_PASSWORD or any(unicodedata.category(c) == "Cs" for c in value):
        raise invalid("Le champ « password » est invalide.")
    return value


def new_password(data):
    value = password(data)
    if len(value) < MIN_PASSWORD:
        raise invalid(f"Le mot de passe doit contenir au moins {MIN_PASSWORD} caractères.")
    if value.lower() == email(data):
        raise invalid("Le mot de passe doit être différent de l'adresse e-mail.")
    return value


def role(data):
    value = data.get("role")
    if value not in ("member", "admin"):
        raise invalid("Le champ « role » doit valoir « member » ou « admin ».")
    return value


def integer(data, field, maximum):
    value = data.get(field)
    # type() et non isinstance() : True est un int en Python.
    if type(value) is not int or not 1 <= value <= maximum:
        raise invalid(f"Le champ « {field} » doit être un entier entre 1 et {maximum}.")
    return value


def day(data, field):
    value = _string(data, field)
    try:
        if not _DATE.fullmatch(value):
            raise ValueError
        date.fromisoformat(value)
    except ValueError:
        raise invalid(f"Le champ « {field} » doit être une date AAAA-MM-JJ.") from None
    return value


def period(data):
    start, end = day(data, "start"), day(data, "end")
    if end < start:
        raise invalid("La date de fin précède la date de début.")
    return start, end
