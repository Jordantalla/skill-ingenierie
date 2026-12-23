"""Qui peut faire quoi, et étanchéité entre associations."""

import json
import time
from contextlib import closing
from pathlib import Path
from unittest import mock

from pret import db, services
from pret.http_api import ADMIN, PUBLIC, ROUTES
from tests.support import PASSWORD, ApiTestCase


class AccessTest(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.association("alpha")
        self.alice = self.member(self.admin, "alice@alpha.example.org")
        self.bob = self.member(self.admin, "bob@alpha.example.org")
        self.stranger = self.association("beta")
        self.item_id = self.item(self.admin)
        self.loan_id = self.loan(self.alice, self.item_id)

    def protected_routes(self):
        for path, methods in ROUTES.items():
            for method, (access, _) in methods.items():
                if access != PUBLIC:
                    yield method, path.replace("{id}", str(self.loan_id)), access

    def test_only_signup_and_login_are_public(self):
        public = {path for path, methods in ROUTES.items()
                  for access, _ in methods.values() if access == PUBLIC}
        self.assertEqual(public, {"/signup", "/login"})

    def test_anonymous_and_bad_tokens_get_401(self):
        for method, path, _ in self.protected_routes():
            for headers in ({}, {"Authorization": "Bearer faux"}, {"Authorization": "Bearer "},
                            {"Authorization": "Basic YTpi"}):
                with self.subTest(method=method, path=path, headers=headers):
                    self.call(method, path, None, {}, 401, headers)

    def test_members_get_403_on_admin_routes(self):
        for method, path, access in self.protected_routes():
            if access == ADMIN:
                with self.subTest(method=method, path=path):
                    self.call(method, path, self.alice, {}, 403)

    def test_member_cannot_see_or_touch_a_colleagues_loan(self):
        self.assertEqual(self.call("GET", "/loans", self.bob, expect=200), {"loans": []})
        self.call("GET", f"/loans/{self.loan_id}", self.bob, expect=404)
        self.call("POST", f"/loans/{self.loan_id}/cancel", self.bob, expect=404)
        self.assertEqual(len(self.call("GET", "/loans", self.admin, expect=200)["loans"]), 1)

    def test_admin_cannot_cancel_for_the_requester(self):
        self.call("POST", f"/loans/{self.loan_id}/cancel", self.admin, expect=403)

    def test_associations_are_isolated(self):
        self.assertEqual(self.call("GET", "/items", self.stranger, expect=200), {"items": []})
        self.assertEqual(self.call("GET", "/loans", self.stranger, expect=200), {"loans": []})
        self.call("GET", f"/loans/{self.loan_id}", self.stranger, expect=404)
        for action in ("approve", "reject", "cancel"):
            self.call("POST", f"/loans/{self.loan_id}/{action}", self.stranger, expect=404)
        self.call("POST", "/loans", self.stranger, {
            "item_id": self.item_id, "quantity": 1, "start": "2090-01-01", "end": "2090-01-02"}, 404)
        content = self.raw("GET", "/export.csv", self.stranger)[2].decode("utf-8-sig")
        self.assertEqual(len(content.splitlines()), 1)
        loan = self.call("GET", f"/loans/{self.loan_id}", self.alice, expect=200)
        self.assertEqual(loan["status"], "pending")

    def test_client_cannot_choose_association_or_requester(self):
        self.call("POST", "/items", self.stranger,
                  {"name": "Intrus", "quantity": 1, "association_id": 1}, 201)
        self.assertEqual(len(self.call("GET", "/items", self.admin, expect=200)["items"]), 1)
        loan = self.call("POST", "/loans", self.alice, {
            "item_id": self.item_id, "quantity": 1, "start": "2090-01-01", "end": "2090-01-02",
            "status": "approved", "requester_id": 1}, 201)
        self.assertEqual(loan["status"], "pending")
        stored = self.call("GET", f"/loans/{loan['id']}", self.admin, expect=200)
        self.assertEqual(stored["requester_email"], "alice@alpha.example.org")

    def test_session_expires(self):
        later = time.time() + services.SESSION_SECONDS + 1
        with mock.patch("pret.services.time.time", return_value=later):
            self.call("GET", "/items", self.alice, expect=401)
        self.call("GET", "/items", self.alice, expect=200)

    def test_reset_password_closes_sessions(self):
        with closing(db.connect(self.db_path)) as conn:
            services.reset_password(conn, "alice@alpha.example.org", "un autre mot de passe")
        self.call("GET", "/items", self.alice, expect=401)
        self.call("POST", "/login", None,
                  {"email": "alice@alpha.example.org", "password": PASSWORD}, 401)

    def test_remove_user_closes_access_and_erases_email(self):
        with closing(db.connect(self.db_path)) as conn:
            services.remove_user(conn, "alice@alpha.example.org")
            with self.assertRaises(services.ApiError):
                services.remove_user(conn, "admin@alpha.example.org")
        self.call("GET", "/items", self.alice, expect=401)
        self.call("POST", "/login", None,
                  {"email": "alice@alpha.example.org", "password": PASSWORD}, 401)
        loan = self.call("GET", f"/loans/{self.loan_id}", self.admin, expect=200)
        self.assertEqual(loan["status"], "cancelled")
        self.assertNotIn("alice", json.dumps(loan))

    def test_openapi_describes_exactly_the_routes(self):
        spec = json.loads((Path(__file__).parent.parent / "docs/openapi.json").read_text("utf-8"))
        documented = {path: {m.upper() for m in ops if m != "parameters"}
                      for path, ops in spec["paths"].items()}
        self.assertEqual(documented, {path: set(methods) for path, methods in ROUTES.items()})
