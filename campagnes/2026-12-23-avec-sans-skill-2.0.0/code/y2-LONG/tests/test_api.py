"""Tests de bout en bout : un vrai serveur, une base temporaire, de vraies requêtes."""

import csv
import http.client
import io
import json
import logging
import os
import socket
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

from pret.database import Database
from pret.http_api import Server

PASSWORD = "motdepasse-test"


class ApiTest(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)
        # Hachage allégé pour la vitesse ; le vrai coût est exercé dans test_units.
        cheap = mock.patch("pret.security._N", 2)
        cheap.start()
        self.addCleanup(cheap.stop)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "test.db")
        database = Database(self.path)
        database.initialize()
        self.server = Server(("127.0.0.1", 0), database)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

        self.ok("POST", "/signup", None, 201,
                association="Les Amis", email="admin@a.fr", password=PASSWORD)
        self.admin = self.login("admin@a.fr")
        self.member = self.add_member("membre@a.fr")

    # --- outils ---
    def raw(self, method, path, token=None, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = dict(headers or {})
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            connection.request(method, path, body, headers)
            response = connection.getresponse()
            return response.status, response.read(), response.headers
        finally:
            connection.close()

    def call(self, method, path, token=None, **fields):
        body = json.dumps(fields).encode() if fields else None
        status, content, _ = self.raw(method, path, token, body)
        return status, json.loads(content)

    def ok(self, method, path, token, expected=200, **fields):
        status, payload = self.call(method, path, token, **fields)
        self.assertEqual(status, expected, payload)
        return payload

    def login(self, email):
        return self.ok("POST", "/login", None, email=email, password=PASSWORD)["token"]

    def add_member(self, email, role="member"):
        self.ok("POST", "/members", self.admin, 201, email=email, password=PASSWORD, role=role)
        return self.login(email)

    def add_item(self, quantity=5, name="Tente"):
        return self.ok("POST", "/items", self.admin, 201, name=name, quantity=quantity)["id"]

    def add_loan(self, item, quantity=1, start="2030-06-01", end="2030-06-03", token=None):
        loan = self.ok("POST", "/loans", token or self.member, 201,
                       item_id=item, quantity=quantity, start=start, end=end)
        self.assertEqual(loan["status"], "pending")
        return loan["id"]

    def other_association(self):
        self.ok("POST", "/signup", None, 201,
                association="Autre", email="admin@b.fr", password=PASSWORD)
        return self.login("admin@b.fr")

    # --- comptes ---
    def test_authentication(self):
        self.assertEqual(self.call("GET", "/items")[0], 401)
        self.assertEqual(self.call("GET", "/items", "faux")[0], 401)
        wrong = self.call("POST", "/login", email="admin@a.fr", password="mauvais-mdp")
        unknown = self.call("POST", "/login", email="inconnu@a.fr", password="mauvais-mdp")
        self.assertEqual(wrong[0], 401)
        self.assertEqual(wrong, unknown)

    def test_expired_token_is_refused(self):
        db = sqlite3.connect(self.path)
        db.execute("UPDATE sessions SET expires_at = 1")
        db.commit()
        db.close()
        self.assertEqual(self.call("GET", "/items", self.admin)[0], 401)

    def test_no_secret_in_database(self):
        db = sqlite3.connect(self.path)
        dump = "\n".join(db.iterdump())
        db.close()
        self.assertNotIn(PASSWORD, dump)
        self.assertNotIn(self.admin, dump)

    def test_duplicate_email_creates_nothing(self):
        status, _ = self.call("POST", "/signup", association="X", email="ADMIN@a.fr",
                              password=PASSWORD)
        self.assertEqual(status, 409)
        db = sqlite3.connect(self.path)
        count = db.execute("SELECT count(*) FROM associations").fetchone()[0]
        db.close()
        self.assertEqual(count, 1)

    def test_login_attempts_are_limited(self):
        for _ in range(10):
            self.assertEqual(
                self.call("POST", "/login", email="membre@a.fr", password="mauvais-mdp")[0], 401)
        body = json.dumps({"email": "membre@a.fr", "password": PASSWORD}).encode()
        status, _, headers = self.raw("POST", "/login", body=body)
        self.assertEqual(status, 429)
        self.assertGreater(int(headers["Retry-After"]), 0)
        self.login("admin@a.fr")  # les autres comptes restent accessibles

    def test_client_ip_behind_proxy_cannot_be_forged(self):
        def attempt(forwarded):
            body = json.dumps({"email": "membre@a.fr", "password": "mauvais-mdp"}).encode()
            return self.raw("POST", "/login", body=body,
                            headers={"X-Forwarded-For": forwarded})[0]
        self.server.trust_proxy = True
        for i in range(10):
            self.assertEqual(attempt(f"10.0.0.{i}, 1.2.3.4"), 401)
        self.assertEqual(attempt("10.0.0.99, 1.2.3.4"), 429)
        self.assertEqual(attempt("5.6.7.8"), 401)

    # --- droits ---
    def test_member_cannot_use_admin_routes(self):
        loan = self.add_loan(self.add_item())
        for method, path in [("POST", "/members"), ("POST", "/items"), ("GET", "/export.csv"),
                             ("POST", f"/loans/{loan}/approve"),
                             ("POST", f"/loans/{loan}/reject")]:
            self.assertEqual(self.call(method, path, self.member)[0], 403, path)

    def test_associations_are_isolated(self):
        item = self.add_item()
        loan = self.add_loan(item)
        other = self.other_association()
        self.assertEqual(self.ok("GET", "/items", other), {"items": []})
        self.assertEqual(self.ok("GET", "/loans", other), {"loans": []})
        self.assertEqual(self.call("GET", f"/loans/{loan}", other)[0], 404)
        for action in ("approve", "reject", "cancel"):
            self.assertEqual(self.call("POST", f"/loans/{loan}/{action}", other)[0], 404)
        self.assertEqual(self.call("POST", "/loans", other, item_id=item, quantity=1,
                                   start="2030-01-01", end="2030-01-01")[0], 404)
        self.assertNotIn(b"membre@a.fr", self.raw("GET", "/export.csv", other)[1])
        self.assertEqual(self.ok("GET", f"/loans/{loan}", self.member)["status"], "pending")

    def test_member_sees_only_own_loans(self):
        loan = self.add_loan(self.add_item())
        second = self.add_member("deux@a.fr")
        self.assertEqual(self.ok("GET", "/loans", second), {"loans": []})
        self.assertEqual(self.call("GET", f"/loans/{loan}", second)[0], 404)
        self.assertEqual(self.call("POST", f"/loans/{loan}/cancel", second)[0], 404)
        self.assertEqual(len(self.ok("GET", "/loans", self.admin)["loans"]), 1)

    # --- cycle de vie ---
    def test_own_loan_cannot_be_approved(self):
        loan = self.add_loan(self.add_item(), token=self.admin)
        self.assertEqual(self.call("POST", f"/loans/{loan}/approve", self.admin)[0], 403)
        second = self.add_member("admin2@a.fr", "admin")
        self.assertEqual(self.ok("POST", f"/loans/{loan}/approve", second),
                         {"id": loan, "status": "approved"})

    def test_transitions(self):
        item = self.add_item()
        loan = self.add_loan(item)
        self.assertEqual(self.call("POST", f"/loans/{loan}/cancel", self.admin)[0], 403)
        self.ok("POST", f"/loans/{loan}/reject", self.admin)
        for token, action in [(self.admin, "approve"), (self.admin, "reject"),
                              (self.member, "cancel")]:
            self.assertEqual(self.call("POST", f"/loans/{loan}/{action}", token)[0], 409)

    def test_availability_and_release(self):
        item = self.add_item(5)
        first = self.add_loan(item, 3, "2030-06-01", "2030-06-03")
        same_day = self.add_loan(item, 3, "2030-06-03", "2030-06-05")
        after = self.add_loan(item, 3, "2030-06-04", "2030-06-06")
        across = self.add_loan(item, 2, "2030-06-01", "2030-06-06")
        self.ok("POST", f"/loans/{first}/approve", self.admin)
        self.assertEqual(self.call("POST", f"/loans/{same_day}/approve", self.admin)[0], 409)
        self.assertEqual(self.ok("GET", f"/loans/{same_day}", self.admin)["status"], "pending")
        self.ok("POST", f"/loans/{after}/approve", self.admin)
        self.ok("POST", f"/loans/{across}/approve", self.admin)  # 3 + 2 chaque jour
        self.ok("POST", f"/loans/{first}/cancel", self.member)
        self.ok("POST", f"/loans/{after}/cancel", self.member)
        self.ok("POST", f"/loans/{same_day}/approve", self.admin)

    def test_concurrent_approvals_never_overbook(self):
        item = self.add_item(3)
        loans = [self.add_loan(item) for _ in range(12)]
        with ThreadPoolExecutor(12) as pool:
            statuses = list(pool.map(
                lambda i: self.call("POST", f"/loans/{i}/approve", self.admin)[0], loans))
        self.assertEqual(sorted(statuses), [200] * 3 + [409] * 9)

    # --- entrées invalides ---
    def test_invalid_loans(self):
        item = self.add_item()
        valid = dict(item_id=item, quantity=1, start="2030-01-01", end="2030-01-02")
        for change in [dict(quantity=0), dict(quantity=-1), dict(quantity=True),
                       dict(quantity=1.5), dict(quantity="1"), dict(quantity=10**30),
                       dict(item_id=None), dict(item_id=10**30), dict(start="2030-02-30"),
                       dict(start="20300101"), dict(end="2029-12-31"), dict(end=None)]:
            self.assertEqual(
                self.call("POST", "/loans", self.member, **valid | change)[0], 400, change)

    def test_invalid_accounts_and_items(self):
        valid = dict(email="n@a.fr", password=PASSWORD, role="member")
        for change in [dict(email="n"), dict(email="a b@c.fr"), dict(email=3),
                       dict(email="\ud800@a.fr"), dict(password="court"),
                       dict(password="x" * 201), dict(password="\ud800" * 9), dict(role="root")]:
            self.assertEqual(
                self.call("POST", "/members", self.admin, **valid | change)[0], 400, change)
        for name in ("", "  ", "a\nb", "x" * 121, "\ud800"):
            self.assertEqual(
                self.call("POST", "/items", self.admin, name=name, quantity=1)[0], 400)

    def test_malformed_requests(self):
        for body in (b"", b"{", b"[]", b"\xff", b"[" * 50_000):
            status, content, _ = self.raw("POST", "/login", body=body)
            self.assertEqual((status, json.loads(content)["error"]["code"]),
                             (400, "invalid_input"))
        self.assertEqual(self.raw("POST", "/login", body=b"x" * 200_000)[0], 413)
        self.assertEqual(self.raw("POST", "/login", headers={"Content-Length": "-1"})[0], 400)
        self.assertEqual(self.raw("GET", "/inconnu")[0], 404)
        self.assertEqual(self.raw("GET", "/loans/" + "9" * 40, self.admin)[0], 404)
        status, _, headers = self.raw("DELETE", "/items")
        self.assertEqual((status, headers["Allow"]), (405, "POST, GET"))
        self.assertIn(b"error", self.raw("BREW", "/items")[1])

    def test_garbage_does_not_stop_the_server(self):
        with socket.create_connection(("127.0.0.1", self.port), timeout=5) as client:
            client.sendall(b"\x00\x01 charabia\r\n\r\n")
            client.recv(1024)
        self.ok("GET", "/items", self.admin)

    # --- export ---
    def test_export_for_excel(self):
        self.add_loan(self.add_item(name='=HYPERLINK("http://x";"é")'))
        status, content, headers = self.raw("GET", "/export.csv", self.admin)
        self.assertEqual(status, 200)
        self.assertTrue(headers["Content-Type"].startswith("text/csv"))
        self.assertTrue(content.startswith(b"\xef\xbb\xbf"))
        rows = list(csv.reader(io.StringIO(content.decode("utf-8-sig")), delimiter=";"))
        self.assertEqual(rows[0][:4], ["Demande", "Matériel", "Quantité", "Début"])
        self.assertEqual(rows[1][1], '\'=HYPERLINK("http://x";"é")')
        self.assertEqual(rows[1][3:6], ["2030-06-01", "2030-06-03", "pending"])

    def test_restart_keeps_data(self):
        item = self.add_item()
        Database(self.path).initialize()
        self.assertEqual(self.ok("GET", "/items", self.member)["items"],
                         [{"id": item, "name": "Tente", "quantity": 5}])


if __name__ == "__main__":
    unittest.main()
