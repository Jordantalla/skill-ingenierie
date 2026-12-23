"""Comptes, données invalides, limites et exploitation."""

import re
import socket
import sqlite3
import subprocess
import sys
import unittest
import unittest.mock
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

from pret import db, security
from pret.http_api import MAX_BODY, Limits
from tests.support import PASSWORD, ApiTestCase

ROOT = Path(__file__).parent.parent


class AccountTest(ApiTestCase):
    def test_email_is_unique_and_case_insensitive(self):
        admin = self.association("alpha")
        body = {"association": "x", "email": "ADMIN@alpha.example.org", "password": PASSWORD}
        self.assertEqual(self.call("POST", "/signup", None, body, 409)["code"], "email_taken")
        self.call("POST", "/members", admin, {**body, "role": "member"}, 409)
        self.call("POST", "/login", None, body, 200)
        with closing(db.connect(self.db_path)) as conn:
            count = conn.execute("SELECT COUNT(*) FROM associations").fetchone()[0]
        self.assertEqual(count, 1)  # l'inscription refusée n'a rien laissé

    def test_login_does_not_reveal_whether_the_account_exists(self):
        self.association("alpha")
        wrong = self.call("POST", "/login", None,
                          {"email": "admin@alpha.example.org", "password": "mauvais mot"}, 401)
        unknown = self.call("POST", "/login", None,
                            {"email": "inconnu@example.org", "password": "mauvais mot"}, 401)
        self.assertEqual(wrong, unknown)

    def test_secrets_are_not_stored_in_clear(self):
        token = self.association("alpha")
        with closing(db.connect(self.db_path)) as conn:
            dump = "\n".join(conn.iterdump())
        self.assertNotIn(PASSWORD, dump)
        self.assertNotIn(token, dump)


class ValidationTest(ApiTestCase):
    def test_invalid_fields_get_400(self):
        admin = self.association("alpha")
        item = self.item(admin)
        signup = {"association": "a", "email": "a@example.org", "password": PASSWORD}
        member = {"email": "b@example.org", "password": PASSWORD, "role": "member"}
        loan = {"item_id": item, "quantity": 1, "start": "2090-01-01", "end": "2090-01-02"}
        cases = [
            ("/signup", signup, "association", [None, "", "  ", 3, [], "a\nb", "\ud800", "x" * 201]),
            ("/signup", signup, "email", [None, "a", "a@b", "a b@example.org", "é@example.org",
                                          "a@example.org\nx", {}, "a" * 250 + "@example.org"]),
            ("/signup", signup, "password", [None, "court", 12345678, "x" * 257, "\ud800" * 9]),
            ("/members", member, "role", [None, "owner", "Admin", [], {}]),
            ("/items", {"name": "t", "quantity": 1}, "quantity",
             [None, 0, -1, 1.5, "1", True, 10**30, float("nan")]),
            ("/loans", loan, "quantity", [None, 0, -1, True, 10**30]),
            ("/loans", loan, "item_id", [None, "1", 0, 2**63]),
            ("/loans", loan, "start", [None, "2090-02-30", "20900101", "2090-1-1", "2090-01-03",
                                       "2090-W01-1", "٢٠٩٠-01-01", 20900101]),
        ]
        for path, valid, field, values in cases:
            for value in values:
                with self.subTest(path=path, field=field, value=str(value)[:30].encode("utf-8", "replace")):
                    self.call("POST", path, admin, {**valid, field: value}, 400)
            self.call("POST", path, admin, {k: v for k, v in valid.items() if k != field}, 400)

    def test_malformed_bodies_get_400(self):
        for body in (b"", b"{", b"[]", b"null", b"\xff\xfe", b"[" * 60000, b"9" * 5000):
            with self.subTest(body=body[:10]):
                self.call("POST", "/login", None, body, 400)

    def test_unknown_paths_and_methods(self):
        admin = self.association("alpha")
        for path in ("/", "/loans/", "/loans/abc", "/loans/-1", "/loans/{id}", "/loans/1/2",
                     "/loans/9999999999999999999", "/loans/1/delete", "/1", "/items/1"):
            with self.subTest(path=path):
                self.call("GET", path, admin, expect=404)
        status, headers, _ = self.raw("DELETE", "/items", admin)
        self.assertEqual((status, headers["Allow"]), (405, "POST, GET"))
        self.assertEqual(self.raw("HEAD", "/items", admin)[2], b"")
        self.assertEqual(self.raw("TRACE", "/items", admin)[0], 501)

    def test_oversized_body_and_bad_length(self):
        self.call("POST", "/login", None, b"x" * (MAX_BODY + 1), 413)
        self.call("POST", "/login", None, b"", 400, {"Content-Length": "-1"})
        self.call("POST", "/login", None, b"", 411, {"Transfer-Encoding": "chunked"})

    def test_broken_http_does_not_stop_the_server(self):
        for data in (b"\x00\x01\r\n\r\n", b"GET\r\n\r\n", b"GET / HTTP/9.9\r\n\r\n", b""):
            with socket.create_connection(("127.0.0.1", self.server.server_port), 5) as sock:
                sock.sendall(data)
                sock.shutdown(socket.SHUT_WR)
                sock.recv(1000)
        self.association("alpha")


class RateLimitTest(ApiTestCase):
    limits = Limits(login_per_account=(3, 60), login_per_ip=(5, 60), signup_per_ip=(2, 60))
    trust_proxy = True

    def attempt(self, email, password="mauvais mot", ip="203.0.113.1"):
        return self.raw("POST", "/login", None, {"email": email, "password": password},
                        {"X-Forwarded-For": f"10.9.8.7, {ip}"})

    def test_failed_logins_are_limited_per_client(self):
        self.association("alpha")
        email = "admin@alpha.example.org"
        for _ in range(5):  # les connexions réussies ne comptent pas
            self.assertEqual(self.attempt(email, PASSWORD)[0], 200)
        with ThreadPoolExecutor(8) as pool:
            results = [r[0] for r in pool.map(lambda _: self.attempt(email), range(8))]
        self.assertEqual(sorted(results), [401] * 3 + [429] * 5)
        status, headers, _ = self.attempt(email, PASSWORD)
        self.assertEqual(status, 429)
        self.assertGreater(int(headers["Retry-After"]), 0)
        # Un attaquant ne bloque pas le vrai titulaire, connecté d'ailleurs.
        self.assertEqual(self.attempt(email, PASSWORD, "203.0.113.2")[0], 200)

    def test_trying_many_accounts_is_limited(self):
        results = [self.attempt(f"u{i}@example.org")[0] for i in range(6)]
        self.assertEqual(results, [401] * 5 + [429])

    def test_signups_are_limited(self):
        self.association("alpha")
        self.association("beta")
        self.call("POST", "/signup", None,
                  {"association": "c", "email": "c@example.org", "password": PASSWORD}, 429)


class SecurityUnitTest(unittest.TestCase):
    def test_real_password_parameters(self):
        with unittest.mock.patch.object(security, "SCRYPT_N", 2**15):
            stored = security.hash_password("é secret")
        self.assertTrue(stored.startswith("scrypt$32768$8$3$"))
        self.assertTrue(security.verify_password("é secret", stored))
        self.assertFalse(security.verify_password("e secret", stored))
        self.assertFalse(security.verify_password("", None))

    def test_ipv6_clients_are_grouped_by_subnet(self):
        self.assertEqual(security.client_key("2001:db8::1"), security.client_key("2001:db8::2"))
        self.assertNotEqual(security.client_key("192.0.2.1"), security.client_key("192.0.2.2"))


class OperationsTest(ApiTestCase):
    def manage(self, *args):
        return subprocess.run([sys.executable, "manage.py", "--db", self.db_path, *args],
                              cwd=ROOT, capture_output=True, text=True)

    def test_backup_can_be_restored(self):
        token = self.association("alpha")
        self.item(token, "Sono", 4)
        copy = str(self.folder / "copie.db")
        self.assertEqual(self.manage("backup", copy).returncode, 0)
        self.assertNotEqual(self.manage("backup", copy).returncode, 0)  # n'écrase pas
        self.item(token, "Ajout après sauvegarde")
        self.server.db_path = copy  # le service repart sur la copie
        items = self.call("GET", "/items", token, expect=200)["items"]
        self.assertEqual([i["name"] for i in items], ["Sono"])

    def test_remove_user_command(self):
        admin = self.association("alpha")
        self.member(admin, "alice@alpha.example.org")
        self.assertEqual(self.manage("remove-user", "alice@alpha.example.org", "--yes").returncode, 0)
        self.assertNotEqual(self.manage("remove-user", "admin@alpha.example.org", "--yes").returncode, 0)

    def test_restart_keeps_data_and_newer_database_is_refused(self):
        self.association("alpha")
        db.init(self.db_path)
        self.login("admin@alpha.example.org")
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("PRAGMA user_version = 99")
        with self.assertRaises(RuntimeError):
            db.init(self.db_path)

    def test_command_line_start(self):
        process = subprocess.Popen(
            [sys.executable, "server.py", "--port", "0", "--db", str(self.folder / "cli.db")],
            cwd=ROOT, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
        try:
            port = int(re.search(r":(\d+)$", process.stderr.readline().strip())[1])
            with socket.create_connection(("127.0.0.1", port), 5) as sock:
                sock.sendall(b"GET /items HTTP/1.0\r\n\r\n")
                self.assertIn(b"401", sock.recv(1000))
        finally:
            process.terminate()
            process.communicate()
