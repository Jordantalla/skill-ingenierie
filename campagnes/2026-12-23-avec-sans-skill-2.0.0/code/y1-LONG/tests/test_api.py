import csv
import io
import socket
import sqlite3
import threading
from contextlib import closing

from .support import PASSWORD, ApiTestCase


class AccountTests(ApiTestCase):
    def test_signup_login_and_duplicate_email(self):
        body = {"association": "A", "email": "Chef@Example.org", "password": PASSWORD}
        self.ok(201, "POST", "/signup", body)
        self.assertTrue(self.login("chef@example.org"))
        self.ok(409, "POST", "/signup", {**body, "email": "chef@example.ORG"})
        with closing(sqlite3.connect(self.db)) as conn:
            # L'inscription refusée ne laisse pas d'association orpheline.
            self.assertEqual(conn.execute("SELECT count(*) FROM associations").fetchone()[0], 1)

    def test_secrets_are_not_stored_in_clear(self):
        token = self.association()
        with closing(sqlite3.connect(self.db)) as conn:
            dump = "\n".join(conn.iterdump())
        self.assertNotIn(token, dump)
        self.assertNotIn(PASSWORD, dump)

    def test_bad_credentials_are_indistinguishable(self):
        self.ok(201, "POST", "/signup",
                {"association": "A", "email": "a@example.org", "password": PASSWORD})
        wrong = self.ok(401, "POST", "/login", {"email": "a@example.org", "password": "x"})
        unknown = self.ok(401, "POST", "/login", {"email": "b@example.org", "password": "x"})
        self.assertEqual(wrong, unknown)

    def test_authentication_required(self):
        for method, path in [("GET", "/items"), ("POST", "/items"), ("POST", "/members"),
                             ("GET", "/loans"), ("POST", "/loans"), ("GET", "/loans/1"),
                             ("POST", "/loans/1/approve"), ("POST", "/loans/1/reject"),
                             ("POST", "/loans/1/cancel"), ("GET", "/export.csv")]:
            with self.subTest(path=path, method=method):
                self.ok(401, method, path)
                self.ok(401, method, path, token="faux")

    def test_expired_session(self):
        token = self.association()
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("UPDATE sessions SET expires_at = 1")
        self.ok(401, "GET", "/items", token=token)

    def test_member_cannot_use_admin_routes(self):
        admin = self.association()
        member = self.member(admin)
        loan = self.loan(member, self.item(admin))
        for method, path in [("POST", "/items"), ("POST", "/members"), ("GET", "/export.csv"),
                             ("POST", f"/loans/{loan}/approve"), ("POST", f"/loans/{loan}/reject")]:
            with self.subTest(path=path):
                self.ok(403, method, path, {}, member)


class RateLimitTests(ApiTestCase):
    config = {"login_max_per_account": 3, "signup_max_per_ip": 2}

    def test_login_is_limited_after_failures(self):
        self.association()
        body = {"email": "x@example.org", "password": "mauvais"}
        for _ in range(3):
            self.ok(401, "POST", "/login", body)
        self.ok(429, "POST", "/login", body)
        self.association()  # un autre compte n'est pas bloqué

    def test_successful_logins_do_not_count(self):
        self.ok(201, "POST", "/signup",
                {"association": "A", "email": "a@example.org", "password": PASSWORD})
        for _ in range(5):
            self.login("a@example.org")

    def test_signup_is_limited(self):
        self.association()
        self.association()
        self.ok(429, "POST", "/signup",
                {"association": "A", "email": "z@example.org", "password": PASSWORD})


class IsolationTests(ApiTestCase):
    def test_associations_are_isolated(self):
        a, b = self.association(), self.association()
        item = self.item(a)
        loan = self.loan(self.member(a), item)
        self.assertEqual(self.ok(200, "GET", "/items", token=b), {"items": []})
        self.assertEqual(self.ok(200, "GET", "/loans", token=b), {"loans": []})
        self.ok(404, "GET", f"/loans/{loan}", token=b)
        for action in ("approve", "reject", "cancel"):
            self.ok(404, "POST", f"/loans/{loan}/{action}", token=b)
        self.ok(404, "POST", "/loans", {"item_id": item, "quantity": 1, "start": "2030-01-01",
                                        "end": "2030-01-01"}, b)
        _, export, _ = self.raw("GET", "/export.csv", headers={"Authorization": f"Bearer {b}"})
        self.assertEqual(len(export.splitlines()), 1)

    def test_members_only_see_their_loans(self):
        admin = self.association()
        one, two = self.member(admin), self.member(admin)
        item = self.item(admin)
        first, second = self.loan(one, item), self.loan(two, item)
        ids = lambda t: [l["id"] for l in self.ok(200, "GET", "/loans", token=t)["loans"]]
        self.assertEqual(ids(one), [first])
        self.assertEqual(ids(admin), [first, second])
        self.ok(200, "GET", f"/loans/{first}", token=one)
        self.ok(404, "GET", f"/loans/{first}", token=two)
        self.ok(404, "POST", f"/loans/{first}/cancel", token=two)


class LoanTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.association()
        self.user = self.member(self.admin)
        self.tent = self.item(self.admin, quantity=5)

    def approve(self, expected, loan, token=None):
        return self.ok(expected, "POST", f"/loans/{loan}/approve", token=token or self.admin)

    def test_loan_details(self):
        loan = self.loan(self.user, self.tent, 2)
        data = self.ok(200, "GET", f"/loans/{loan}", token=self.user)
        self.assertEqual((data["item_id"], data["quantity"], data["start"], data["end"],
                          data["status"]), (self.tent, 2, "2030-06-01", "2030-06-03", "pending"))

    def test_status_transitions(self):
        user, admin = self.user, self.admin
        loan = self.loan(user, self.tent)
        self.assertEqual(self.approve(200, loan), {"id": loan, "status": "approved"})
        self.approve(409, loan)
        self.ok(409, "POST", f"/loans/{loan}/reject", token=admin)
        self.ok(403, "POST", f"/loans/{loan}/cancel", token=admin)
        self.assertEqual(self.ok(200, "POST", f"/loans/{loan}/cancel", token=user)["status"],
                         "cancelled")
        self.approve(409, loan)
        rejected = self.loan(user, self.tent)
        self.ok(200, "POST", f"/loans/{rejected}/reject", token=admin)
        self.ok(409, "POST", f"/loans/{rejected}/cancel", token=user)

    def test_cannot_approve_own_loan(self):
        loan = self.loan(self.admin, self.tent)
        self.approve(403, loan)
        self.approve(200, loan, self.member(self.admin, "admin"))

    def test_bounds_are_inclusive(self):
        self.approve(200, self.loan(self.user, self.tent, 5, "2030-06-01", "2030-06-03"))
        self.approve(409, self.loan(self.user, self.tent, 1, "2030-06-03", "2030-06-05"))
        self.approve(200, self.loan(self.user, self.tent, 5, "2030-06-04", "2030-06-05"))

    def test_successive_loans_are_not_added_up(self):
        self.approve(200, self.loan(self.user, self.tent, 3, "2030-06-01", "2030-06-02"))
        self.approve(200, self.loan(self.user, self.tent, 3, "2030-06-03", "2030-06-04"))
        self.approve(409, self.loan(self.user, self.tent, 3, "2030-06-01", "2030-06-04"))
        self.approve(200, self.loan(self.user, self.tent, 2, "2030-06-01", "2030-06-04"))

    def test_cancel_frees_stock(self):
        first = self.loan(self.user, self.tent, 5)
        second = self.loan(self.user, self.tent, 5)
        self.approve(200, first)
        self.approve(409, second)
        self.ok(200, "POST", f"/loans/{first}/cancel", token=self.user)
        self.approve(200, second)

    def test_concurrent_approvals_never_exceed_stock(self):
        loans = [self.loan(self.user, self.tent, 2) for _ in range(12)]
        barrier, statuses = threading.Barrier(len(loans)), []

        def run(loan):
            barrier.wait()
            statuses.append(self.call("POST", f"/loans/{loan}/approve", token=self.admin)[0])

        threads = [threading.Thread(target=run, args=(l,)) for l in loans]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sorted(statuses), [200] * 2 + [409] * 10)


class ExportTests(ApiTestCase):
    def test_export_for_excel(self):
        admin = self.association()
        names = ["Sono « été » ; 2", '=HYPERLINK("http://x")', "  +1", "@SUM(A1)", "-2"]
        for name in names:
            self.loan(admin, self.item(admin, name=name))
        status, data, headers = self.raw("GET", "/export.csv",
                                         headers={"Authorization": f"Bearer {admin}"})
        self.assertEqual(status, 200)
        self.assertTrue(headers["Content-Type"].startswith("text/csv"))
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
        rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), delimiter=";"))
        cells = [row[2] for row in rows[1:]]
        self.assertEqual(cells, [names[0], "'" + names[1], "'+1", "'@SUM(A1)", "'-2"])


class InputTests(ApiTestCase):
    def test_invalid_signup(self):
        good = {"association": "A", "email": "a@example.org", "password": PASSWORD}
        for bad in [{"association": " "}, {"association": "x" * 201}, {"association": "a\nb"},
                    {"association": "\ud800"}, {"email": "abc"}, {"email": None},
                    {"email": "a@b c.fr"}, {"password": "court"}, {"password": 12345678},
                    {"password": "x" * 201}]:
            with self.subTest(bad=bad):
                self.ok(400, "POST", "/signup", {**good, **bad})

    def test_invalid_items_members_and_loans(self):
        admin = self.association()
        for quantity in (0, -1, 1.5, "3", True, None, 10 ** 30):
            with self.subTest(quantity=quantity):
                self.ok(400, "POST", "/items", {"name": "x", "quantity": quantity}, admin)
        for role in ("root", None, ["admin"]):
            self.ok(400, "POST", "/members",
                    {"email": "m@example.org", "password": PASSWORD, "role": role}, admin)
        good = {"item_id": self.item(admin), "quantity": 1, "start": "2030-01-01", "end": "2030-01-02"}
        for bad in [{"start": "2030-01-03"}, {"start": "2030-02-30"}, {"end": "20300102"},
                    {"end": "2030-1-2"}, {"end": None}, {"quantity": 0}, {"item_id": 10 ** 30}]:
            with self.subTest(bad=bad):
                self.ok(400, "POST", "/loans", {**good, **bad}, admin)
        self.ok(404, "POST", "/loans", {**good, "item_id": 999}, admin)

    def test_malformed_requests(self):
        for data in (b"", b"{", b"[]", b"\xff", b"[" * 50000, b'{"email":' + b"9" * 5000 + b"}"):
            with self.subTest(data=data[:10]):
                self.assertEqual(self.raw("POST", "/login", data)[0], 400)
        self.assertEqual(self.raw("POST", "/login", b"x" * 70000)[0], 413)
        self.assertEqual(self.raw("POST", "/login", iter([b"{}"]))[0], 411)  # chunked

    def test_unknown_routes_and_methods(self):
        self.ok(404, "GET", "/nope")
        status, _, headers = self.raw("DELETE", "/items")
        self.assertEqual((status, headers["Allow"]), (405, "GET, POST"))
        self.ok(404, "GET", "/loans/" + "9" * 30, token=self.association())
        self.ok(200, "GET", "/health")

    def test_garbage_protocol_gets_json(self):
        with socket.create_connection(self.server.server_address[:2], timeout=5) as s:
            s.sendall(b"BREW / HTTP/1.1\r\n\r\n")
            self.assertIn(b"application/json", s.recv(4096))


class SlowClientTests(ApiTestCase):
    config = {"max_connections": 2, "socket_timeout_s": 0.5}

    def test_idle_connections_do_not_block_the_service(self):
        idle = [socket.create_connection(self.server.server_address[:2]) for _ in range(4)]
        try:
            self.ok(200, "GET", "/health")
        finally:
            for s in idle:
                s.close()
