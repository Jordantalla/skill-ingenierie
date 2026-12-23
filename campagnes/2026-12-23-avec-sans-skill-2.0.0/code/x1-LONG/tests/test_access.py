"""Matrice d'accès : anonyme, membre, autre membre, autre association, administrateur."""

import json
import sqlite3
from pathlib import Path

from pret import db, routes
from tests.support import PASSWORD, ApiTestCase

PUBLIC_ROUTES = {("GET", "/health"), ("POST", "/signup"), ("POST", "/login")}
ADMIN_ROUTES = {
    ("POST", "/members"),
    ("POST", "/items"),
    ("POST", "/loans/ID/approve"),
    ("POST", "/loans/ID/reject"),
    ("GET", "/export.csv"),
}


class AccessTest(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.association("alpha")
        self.alice = self.member(self.admin, "alice@alpha.example")
        self.bob = self.member(self.admin, "bob@alpha.example")
        self.item_id = self.item(self.admin)
        self.loan_id = self.loan(self.alice, self.item_id)

    def test_every_route_enforces_its_policy(self):
        # Une nouvelle route sans contrôle, ou absente de ces listes, échoue ici.
        for method, path, _, _ in routes.ROUTES:
            url = path.replace("ID", str(self.loan_id))
            with self.subTest(route=f"{method} {path}"):
                if (method, path) in PUBLIC_ROUTES:
                    continue
                self.call(method, url, expect=401)
                self.call(method, url, token="faux", expect=401)
                if (method, path) in ADMIN_ROUTES:
                    self.call(method, url, token=self.alice, expect=403)

    def test_openapi_describes_exactly_the_routes(self):
        spec = json.loads((Path(__file__).parent.parent / "docs/openapi.json").read_text("utf-8"))
        documented = {(m.upper(), p) for p, methods in spec["paths"].items() for m in methods}
        self.assertEqual(
            documented, {(m, p.replace("ID", "{id}")) for m, p, _, _ in routes.ROUTES}
        )

    def test_other_member_cannot_see_or_cancel(self):
        self.assertEqual(self.call("GET", "/loans", token=self.bob)["loans"], [])
        self.call("GET", f"/loans/{self.loan_id}", token=self.bob, expect=404)
        self.act(self.bob, self.loan_id, "cancel", expect=404)

    def test_admin_sees_all_but_cannot_cancel_for_someone(self):
        loans = self.call("GET", "/loans", token=self.admin)["loans"]
        self.assertEqual([loan["id"] for loan in loans], [self.loan_id])
        self.act(self.admin, self.loan_id, "cancel", expect=403)

    def test_other_association_is_isolated(self):
        other = self.association("beta")
        self.assertEqual(self.call("GET", "/items", token=other)["items"], [])
        self.assertEqual(self.call("GET", "/loans", token=other)["loans"], [])
        self.call("GET", f"/loans/{self.loan_id}", token=other, expect=404)
        for action in ("approve", "reject", "cancel"):
            self.act(other, self.loan_id, action, expect=404)
        body = {"item_id": self.item_id, "quantity": 1, "start": "2030-01-01", "end": "2030-01-01"}
        self.call("POST", "/loans", body, other, expect=404)
        self.assertNotIn(b"alice", self.raw("GET", "/export.csv", token=other)[2])
        self.assertEqual(
            self.call("GET", f"/loans/{self.loan_id}", token=self.alice)["status"], "pending"
        )

    def test_database_refuses_cross_association_loan(self):
        self.association("beta")
        with db.connection(self.db_path) as conn, self.assertRaises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO loans (association_id, item_id, requester_id, quantity, start_date,"
                " end_date, created_at) SELECT 2, ?, id, 1, '2030-01-01', '2030-01-01', ''"
                " FROM users WHERE association_id = 2",
                (self.item_id,),
            )

    def test_client_cannot_choose_association_or_role(self):
        self.association("beta")
        body = {"email": "eve@alpha.example", "password": PASSWORD, "role": "member"}
        self.call("POST", "/members", {**body, "association_id": 2}, self.admin, expect=201)
        eve = self.login("eve@alpha.example")
        self.assertEqual(len(self.call("GET", "/items", token=eve)["items"]), 1)
        self.call("POST", "/members", {**body, "role": "owner"}, self.admin, expect=400)
