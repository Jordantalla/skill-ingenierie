"""Mots de passe, jetons et limitation des tentatives."""

import hashlib
import hmac
import secrets
import threading
import time

from .errors import TooManyRequests

# Paramètres scrypt recommandés par l'OWASP (16 Mio par calcul).
_N, _R, _P = 2**14, 8, 5
_MAXMEM = 64 * 2**20
# Borne la mémoire et le CPU consommés par des connexions simultanées.
_hash_slots = threading.BoundedSemaphore(4)


def _scrypt(password, salt, n, r, p):
    with _hash_slots:
        return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p,
                              maxmem=_MAXMEM)


def hash_password(password):
    """Les paramètres sont stockés avec l'empreinte pour pouvoir les durcir."""
    salt = secrets.token_bytes(16)
    digest = _scrypt(password, salt, _N, _R, _P)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${digest.hex()}"


def verify_password(password, stored):
    _, n, r, p, salt, expected = stored.split("$")
    digest = _scrypt(password, bytes.fromhex(salt), int(n), int(r), int(p))
    return hmac.compare_digest(digest, bytes.fromhex(expected))


# Vérifié quand l'e-mail est inconnu, pour que le temps de réponse ne révèle
# pas quels comptes existent.
DUMMY_HASH = f"scrypt${_N}${_R}${_P}${'00' * 16}${'00' * 64}"


def new_token():
    return secrets.token_urlsafe(32)


def hash_token(token):
    """Seule l'empreinte est en base : une fuite du fichier ne donne pas de session."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class RateLimiter:
    """Fenêtre glissante en mémoire (un seul processus, remise à zéro au redémarrage)."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._hits = {}  # clé -> (fenêtre, [instants])

    def hit(self, rules):
        """rules : [(clé, maximum, fenêtre en secondes)]. Compte la tentative ou lève 429."""
        now = self._clock()
        with self._lock:
            if len(self._hits) > 10_000:
                self._hits = {k: v for k, v in self._hits.items() if v[1][-1] > now - v[0]}
            recent = {}
            for key, maximum, window in rules:
                times = [t for t in self._hits.get(key, (0, []))[1] if t > now - window]
                if len(times) >= maximum:
                    raise TooManyRequests("Trop de tentatives, réessayez plus tard.",
                                          int(times[0] + window - now) + 1)
                recent[key] = (window, times + [now])
            self._hits.update(recent)

    def undo(self, rules):
        """Retire la dernière tentative comptée (connexion réussie)."""
        with self._lock:
            for key, _, _ in rules:
                window, times = self._hits.get(key, (0, []))
                if len(times) > 1:
                    self._hits[key] = (window, times[:-1])
                else:
                    self._hits.pop(key, None)
