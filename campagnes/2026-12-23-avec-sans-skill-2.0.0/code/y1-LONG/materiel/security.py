"""Mots de passe, jetons et limitation des tentatives."""
import base64
import hashlib
import hmac
import secrets
import threading
import time
from collections import OrderedDict

# Paramètres scrypt recommandés par l'OWASP (environ 16 Mio par calcul). Ils sont
# enregistrés avec chaque empreinte : les changer n'invalide pas les anciennes.
_N, _R, _P = 2 ** 14, 8, 5
# Borne la mémoire et le CPU consommés par des connexions simultanées.
_scrypt_slots = threading.BoundedSemaphore(4)


def _scrypt(password, salt, n, r, p):
    with _scrypt_slots:
        return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p,
                              maxmem=256 * n * r, dklen=32)


def hash_password(password):
    salt = secrets.token_bytes(16)
    digest = _scrypt(password, salt, _N, _R, _P)
    return "$".join(["scrypt", str(_N), str(_R), str(_P),
                     base64.b64encode(salt).decode(), base64.b64encode(digest).decode()])


# Vérifiée quand l'email est inconnu, pour que le temps de réponse ne révèle
# pas quels comptes existent.
_DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


def verify_password(password, stored):
    _, n, r, p, salt, digest = (stored or _DUMMY_HASH).split("$")
    computed = _scrypt(password, base64.b64decode(salt), int(n), int(r), int(p))
    return hmac.compare_digest(computed, base64.b64decode(digest)) and stored is not None


def new_token():
    return secrets.token_urlsafe(32)


def hash_token(token):
    """Seule l'empreinte est stockée : une fuite de la base ne donne aucun jeton."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class RateLimiter:
    """Compteurs à fenêtre fixe, en mémoire (un seul processus)."""

    MAX_KEYS = 50_000

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._entries = OrderedDict()  # clé -> [compteur, fin de fenêtre]

    def hit(self, key, limit, window):
        """Compte une tentative. Renvoie 0 si elle est permise, sinon l'attente en secondes."""
        now = self._clock()
        with self._lock:
            entry = self._entries.get(key)
            if entry is None or entry[1] <= now:
                self._entries.pop(key, None)
                self._make_room(now)
                entry = self._entries[key] = [0, now + window]
            if entry[0] >= limit:
                return max(entry[1] - now, 1)
            entry[0] += 1
            return 0

    def refund(self, key):
        with self._lock:
            entry = self._entries.get(key)
            if entry and entry[0] > 0:
                entry[0] -= 1

    def reset(self, key):
        with self._lock:
            self._entries.pop(key, None)

    def _make_room(self, now):
        if len(self._entries) < self.MAX_KEYS:
            return
        for key in [k for k, e in self._entries.items() if e[1] <= now]:
            del self._entries[key]
        while len(self._entries) >= self.MAX_KEYS:
            self._entries.popitem(last=False)
