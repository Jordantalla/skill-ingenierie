"""Mots de passe, jetons et limitation des tentatives."""

import hashlib
import hmac
import math
import secrets
import threading
import time
from collections import deque

from .errors import TooManyRequests

# Paramètres scrypt : environ 16 Mio par calcul. Ils sont enregistrés dans chaque
# empreinte, donc modifiables sans invalider les mots de passe existants.
_N, _R, _P = 2**14, 8, 5
# Borne la mémoire et le processeur consommés par des connexions simultanées.
_hash_slots = threading.BoundedSemaphore(4)


def _scrypt(password: str, salt: bytes, n: int, r: int, p: int) -> bytes:
    with _hash_slots:
        return hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p, maxmem=64 * 1024 * 1024)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = _scrypt(password, salt, _N, _R, _P)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    _, n, r, p, salt, digest = stored.split("$")
    actual = _scrypt(password, bytes.fromhex(salt), int(n), int(r), int(p))
    return hmac.compare_digest(actual, bytes.fromhex(digest))


# Vérifiée quand le compte n'existe pas, pour que la durée ne le révèle pas.
DUMMY_HASH = hash_password(secrets.token_hex(16))


def new_token() -> str:
    return secrets.token_urlsafe(32)


def token_digest(token: str) -> str:
    """Seule l'empreinte est stockée : une fuite de la base ne donne aucun jeton."""
    return hashlib.sha256(token.encode()).hexdigest()


class RateLimiter:
    """Fenêtre glissante en mémoire, propre au processus."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._hits: dict[tuple, deque[float]] = {}  # instants d'expiration
        self._next_sweep = 0.0

    def hit(self, *rules: tuple[tuple, int, int]) -> None:
        """Compte une tentative pour chaque règle (clé, maximum, secondes).

        Tout ou rien : si une règle est atteinte, rien n'est compté.
        """
        now = self._clock()
        with self._lock:
            self._sweep(now)
            for key, limit, _ in rules:
                hits = self._hits.get(key)
                while hits and hits[0] <= now:
                    hits.popleft()
                if hits and len(hits) >= limit:
                    raise TooManyRequests(max(1, math.ceil(hits[0] - now)))
            for key, _, window in rules:
                self._hits.setdefault(key, deque()).append(now + window)

    def forgive(self, *keys: tuple) -> None:
        """Retire la dernière tentative : elle a réussi."""
        with self._lock:
            for key in keys:
                if self._hits.get(key):
                    self._hits[key].pop()

    def _sweep(self, now: float) -> None:
        if now < self._next_sweep:
            return
        self._next_sweep = now + 60
        self._hits = {key: hits for key, hits in self._hits.items() if hits and hits[-1] > now}
