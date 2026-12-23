"""Réglages lus dans l'environnement (voir le README)."""

import os
from dataclasses import dataclass


class ConfigError(ValueError):
    pass


def _positive_int(env, name: str, default: int) -> int:
    raw = env.get(name, str(default))
    try:
        value = int(raw)
    except ValueError:
        value = 0
    if value < 1:
        raise ConfigError(f"{name} doit être un entier positif (reçu : {raw!r})")
    return value


@dataclass(frozen=True)
class Settings:
    session_hours: int = 24 * 7
    signups_per_hour: int = 30  # par adresse IP
    trust_proxy: bool = False

    @classmethod
    def from_env(cls, env=os.environ) -> "Settings":
        trust = env.get("PRET_TRUST_PROXY", "0")
        if trust not in ("0", "1"):
            raise ConfigError("PRET_TRUST_PROXY doit valoir 0 ou 1")
        return cls(
            session_hours=_positive_int(env, "PRET_SESSION_HOURS", cls.session_hours),
            signups_per_hour=_positive_int(env, "PRET_SIGNUPS_PER_HOUR", cls.signups_per_hour),
            trust_proxy=trust == "1",
        )
