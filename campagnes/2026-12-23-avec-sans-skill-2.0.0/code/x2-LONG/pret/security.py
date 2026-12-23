"""Mots de passe, jetons et limitation de débit."""

import base64
import hashlib
import hmac
import ipaddress
import secrets
import threading
import time
from collections import deque

from .errors import ApiError

# scrypt : 32 Mio par calcul. Les paramètres sont stockés avec chaque empreinte,
# on peut donc les durcir sans invalider les comptes existants.
SCRYPT_N, SCRYPT_R, SCRYPT_P = 2**15, 8, 3
_MAXMEM = 64 * 1024 * 1024
# Borne la mémoire et le processeur consommables par une rafale de connexions.
_hash_slots = threading.BoundedSemaphore(4)


def _scrypt(password, salt, n, r, p):
    if not _hash_slots.acquire(timeout=10):
        raise ApiError(503, "busy", "Service surchargé, réessayez.", {"Retry-After": "5"})
    try:
        return hashlib.scrypt(
            password.encode(), salt=salt, n=n, r=r, p=p, maxmem=_MAXMEM, dklen=32
        )
    finally:
        _hash_slots.release()


def hash_password(password):
    salt = secrets.token_bytes(16)
    digest = _scrypt(password, salt, SCRYPT_N, SCRYPT_R, SCRYPT_P)
    encoded = (base64.b64encode(part).decode() for part in (salt, digest))
    return "$".join(["scrypt", str(SCRYPT_N), str(SCRYPT_R), str(SCRYPT_P), *encoded])


# Même coût de calcul quand le compte n'existe pas : le temps de réponse ne
# révèle pas quelles adresses sont inscrites.
_DUMMY_HASH = "$".join(
    ["scrypt", str(SCRYPT_N), str(SCRYPT_R), str(SCRYPT_P),
     base64.b64encode(bytes(16)).decode(), base64.b64encode(bytes(32)).decode()]
)


def verify_password(password, stored):
    """`stored` vaut None si le compte n'existe pas : le résultat est alors faux."""
    _, n, r, p, salt, digest = (stored or _DUMMY_HASH).split("$")
    actual = _scrypt(password, base64.b64decode(salt), int(n), int(r), int(p))
    return hmac.compare_digest(actual, base64.b64decode(digest)) and stored is not None


def new_token():
    return secrets.token_urlsafe(32)


def hash_token(token):
    # Jeton aléatoire de 256 bits : un simple SHA-256 suffit, et une copie de la
    # base ne permet pas de se connecter.
    return hashlib.sha256(token.encode()).hexdigest()


def client_key(ip):
    """Regroupe une adresse IPv6 par /64, taille attribuée à un seul abonné."""
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return ip
    if address.version == 6 and not address.ipv4_mapped:
        return str(ipaddress.ip_network((address, 64), strict=False))
    return str(address)


class RateLimiter:
    """Fenêtre glissante en mémoire (un seul processus, remise à zéro au redémarrage)."""

    MAX_KEYS = 50_000

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._hits = {}  # clé -> (fenêtre, instants)

    def hit(self, key, limit, window):
        now = self._clock()
        with self._lock:
            if len(self._hits) >= self.MAX_KEYS:
                self._prune(now)
            _, times = self._hits.setdefault(key, (window, deque()))
            while times and times[0] <= now - window:
                times.popleft()
            if len(times) >= limit:
                retry = int(times[0] + window - now) + 1
                raise ApiError(
                    429, "too_many_requests", "Trop de tentatives, réessayez plus tard.",
                    {"Retry-After": str(retry)},
                )
            times.append(now)

    def undo(self, key):
        with self._lock:
            if key in self._hits and self._hits[key][1]:
                self._hits[key][1].pop()

    def _prune(self, now):
        self._hits = {
            key: (window, times)
            for key, (window, times) in self._hits.items()
            if times and times[-1] > now - window
        }
        if len(self._hits) >= self.MAX_KEYS:
            self._hits.clear()
