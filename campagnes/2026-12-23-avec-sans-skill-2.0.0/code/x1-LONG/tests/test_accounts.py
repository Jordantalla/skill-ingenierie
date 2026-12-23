import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pret import db
from pret.config import ConfigError, Settings
from pret.errors import TooManyRequests
from pret.security import RateLimiter, hash_password, verify_password
from tests.support import PASSWORD, ApiTestCase

ROOT = Path(__file__).parent.parent


class AccountTest(ApiTestCase):
    def test_email_is_unique_and_case_insensitive(self):
        self.association("alpha")
        body = {"association": "x", "email": "ADMIN@alpha.example", "password": PASSWORD}
        self.call("POST", "/signup", body, expect=409)
        with db.connection(self.db_path) as conn:  # rien ne reste de l'échec
            self.assertEqual(conn.execute("SELECT count(*) FROM associations").fetchone()[0], 1)
        self.login("Admin@Alpha.example")

    def test_login_failures_look_identical(self):
        self.association("alpha")
        answers = []
        for email in ("admin@alpha.example", "inconnu@alpha.example"):
            body = {"email": email, "password": "mauvais-mot-de-passe"}
            answer = self.call("POST", "/login", body, expect=401)
            answers.append(answer["detail"])
        self.assertEqual(*answers)

    def test_secrets_are_not_stored_in_clear(self):
        token = self.association("alpha")
        with db.connection(self.db_path) as conn:
            dump = "\n".join(conn.iterdump())
        self.assertNotIn(token, dump)
        self.assertNotIn(PASSWORD, dump)

    def test_expired_session_is_refused(self):
        token = self.association("alpha")
        self.call("GET", "/items", token=token, expect=200)
        with db.connection(self.db_path) as conn:
            conn.execute("UPDATE sessions SET expires_at = '2000-01-01T00:00:00Z'")
        self.call("GET", "/items", token=token, expect=401)

    def test_login_is_rate_limited_even_in_parallel(self):
        self.association("alpha")
        body = {"email": "admin@alpha.example", "password": "mauvais-mot-de-passe"}
        with ThreadPoolExecutor(15) as pool:
            results = list(pool.map(lambda _: self.raw("POST", "/login", body), range(15)))
        self.assertEqual(sorted(r[0] for r in results), [401] * 10 + [429] * 5)
        blocked = next(r for r in results if r[0] == 429)
        self.assertGreater(int(blocked[1]["Retry-After"]), 0)

    def manage(self, *args, stdin=""):
        return subprocess.run(
            [sys.executable, str(ROOT / "manage.py"), *args],
            input=stdin, capture_output=True, text=True, timeout=30,
        )  # fmt: skip

    def test_set_password_command_closes_sessions(self):
        token = self.association("alpha")
        args = ("set-password", "--db", self.db_path, "--email", "admin@alpha.example")
        self.assertEqual(self.manage(*args, stdin="court\n").returncode, 1)
        self.assertEqual(self.manage(*args, stdin="un-nouveau-secret\n").returncode, 0)
        self.call("GET", "/items", token=token, expect=401)
        old = {"email": "admin@alpha.example", "password": PASSWORD}
        self.call("POST", "/login", old, expect=401)
        self.call("POST", "/login", {**old, "password": "un-nouveau-secret"}, expect=200)

    def test_backup_can_be_restored(self):
        token = self.association("alpha")
        self.item(token, name="Barnum")
        copy = str(self.folder / "copie.db")
        self.assertEqual(self.manage("backup", "--db", self.db_path, "--to", copy).returncode, 0)
        self.assertEqual(self.manage("backup", "--db", self.db_path, "--to", copy).returncode, 1)
        self.item(token, name="Après la sauvegarde")
        self.server.db_path = copy
        names = [item["name"] for item in self.call("GET", "/items", token=token)["items"]]
        self.assertEqual(names, ["Barnum"])


class SignupLimitTest(ApiTestCase):
    settings = Settings(signups_per_hour=2)

    def test_signup_is_rate_limited(self):
        self.association("a")
        self.association("b")
        body = {"association": "c", "email": "c@c.example", "password": PASSWORD}
        self.call("POST", "/signup", body, expect=429)
        # Sans proxy déclaré, l'en-tête ne permet pas de contourner la limite.
        spoofed = {"X-Forwarded-For": "203.0.113.9"}
        self.assertEqual(self.raw("POST", "/signup", body, headers=spoofed)[0], 429)


class ProxyTest(ApiTestCase):
    settings = Settings(signups_per_hour=1, trust_proxy=True)

    def test_limit_uses_last_forwarded_address(self):
        def signup(name, forwarded):
            body = {"association": name, "email": f"{name}@x.example", "password": PASSWORD}
            return self.raw("POST", "/signup", body, headers={"X-Forwarded-For": forwarded})[0]

        self.assertEqual(signup("a", "198.51.100.1"), 201)
        self.assertEqual(signup("b", "198.51.100.2"), 201)
        self.assertEqual(signup("c", "10.9.9.9, 198.51.100.1"), 429)


class UnitTest(unittest.TestCase):
    def test_password_hash_cost(self):
        stored = hash_password(PASSWORD)
        self.assertTrue(stored.startswith("scrypt$16384$8$5$"))
        self.assertTrue(verify_password(PASSWORD, stored))
        self.assertFalse(verify_password("autre", stored))

    def test_limiter_window_expires(self):
        now = [0.0]
        limiter = RateLimiter(clock=lambda: now[0])
        limiter.hit((("k",), 1, 60))
        with self.assertRaises(TooManyRequests):
            limiter.hit((("k",), 1, 60))
        now[0] = 61
        limiter.hit((("k",), 1, 60))

    def test_bad_settings_are_refused(self):
        for env in ({"PRET_SESSION_HOURS": "0"}, {"PRET_TRUST_PROXY": "oui"}):
            with self.subTest(env=env), self.assertRaises(ConfigError):
                Settings.from_env(env)
