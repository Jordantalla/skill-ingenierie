import csv
import io
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import date, timedelta

from pret import db
from pret.services import peak_usage
from tests.support import ApiTestCase


class LoanTest(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.association("alpha")
        self.member_token = self.member(self.admin, "membre@alpha.example.org")

    def act(self, action, token, loan_id, expect=200):
        return self.call("POST", f"/loans/{loan_id}/{action}", token, None, expect)

    def test_full_journey(self):
        item = self.item(self.admin, "Barnum", 2)
        self.assertEqual(self.call("GET", "/items", self.member_token, expect=200),
                         {"items": [{"id": item, "name": "Barnum", "quantity": 2}]})
        created = self.call("POST", "/loans", self.member_token, {
            "item_id": item, "quantity": 2, "start": "2090-01-01", "end": "2090-01-01"}, 201)
        self.assertEqual(created["status"], "pending")
        self.assertEqual(self.act("approve", self.admin, created["id"]),
                         {"id": created["id"], "status": "approved"})
        loan = self.call("GET", f"/loans/{created['id']}", self.member_token, expect=200)
        self.assertEqual((loan["status"], loan["item_id"], loan["start"], loan["end"]),
                         ("approved", item, "2090-01-01", "2090-01-01"))

    def test_availability_with_inclusive_bounds(self):
        item = self.item(self.admin)
        self.act("approve", self.admin, self.loan(self.member_token, item, "2090-06-01", "2090-06-03"))
        same_day = self.loan(self.member_token, item, "2090-06-03", "2090-06-05")
        self.assertEqual(self.act("approve", self.admin, same_day, 409)["code"], "insufficient_stock")
        self.assertEqual(
            self.call("GET", f"/loans/{same_day}", self.admin, expect=200)["status"], "pending")
        self.act("approve", self.admin, self.loan(self.member_token, item, "2090-06-04", "2090-06-05"))

    def test_successive_loans_reuse_the_same_equipment(self):
        item = self.item(self.admin, quantity=2)
        for start, end in (("2090-06-01", "2090-06-02"), ("2090-06-03", "2090-06-04")):
            self.act("approve", self.admin, self.loan(self.member_token, item, start, end))
        self.act("approve", self.admin, self.loan(self.member_token, item, "2090-06-01", "2090-06-04"))
        extra = self.loan(self.member_token, item, "2090-06-02", "2090-06-02")
        self.act("approve", self.admin, extra, 409)

    def test_peak_usage(self):
        self.assertEqual(peak_usage([]), 0)
        self.assertEqual(peak_usage([("2090-01-01", "2090-01-05", 2),
                                     ("2090-01-05", "9999-12-31", 3),
                                     ("2090-01-06", "2090-01-07", 1)]), 5)

    def test_quantity_above_stock_is_refused_at_approval(self):
        loan = self.loan(self.member_token, self.item(self.admin, quantity=1), quantity=2)
        self.act("approve", self.admin, loan, 409)

    def test_concurrent_approvals_never_overbook(self):
        item = self.item(self.admin, quantity=3)
        loans = [self.loan(self.member_token, item) for _ in range(12)]
        with ThreadPoolExecutor(12) as pool:
            results = list(pool.map(
                lambda i: self.call("POST", f"/loans/{i}/approve", self.admin)[0], loans))
        self.assertEqual(sorted(results), [200] * 3 + [409] * 9)

    def test_nobody_approves_their_own_loan(self):
        loan = self.loan(self.admin, self.item(self.admin))
        self.act("approve", self.admin, loan, 403)
        second = self.member(self.admin, "admin2@alpha.example.org", "admin")
        self.act("approve", second, loan)

    def test_status_transitions(self):
        item = self.item(self.admin, quantity=9)
        rejected = self.loan(self.member_token, item)
        self.assertEqual(self.act("reject", self.admin, rejected)["status"], "rejected")
        cancelled = self.loan(self.member_token, item)
        self.assertEqual(self.act("cancel", self.member_token, cancelled)["status"], "cancelled")
        for loan in (rejected, cancelled):
            self.act("approve", self.admin, loan, 409)
            self.act("reject", self.admin, loan, 409)
            self.act("cancel", self.member_token, loan, 409)
        approved = self.loan(self.member_token, item)
        self.act("approve", self.admin, approved)
        self.act("approve", self.admin, approved, 409)
        self.act("reject", self.admin, approved, 409)

    def test_cancelling_an_approved_loan_frees_stock_until_it_starts(self):
        item = self.item(self.admin)
        future = self.loan(self.member_token, item)
        self.act("approve", self.admin, future)
        self.act("cancel", self.member_token, future)
        self.act("approve", self.admin, self.loan(self.member_token, item))
        today = date.today()
        running = self.loan(self.member_token, item, str(today - timedelta(1)), str(today + timedelta(1)))
        self.act("approve", self.admin, running)
        self.assertEqual(self.act("cancel", self.member_token, running, 409)["code"], "loan_started")

    def test_export_opens_safely_in_excel(self):
        item = self.item(self.admin, '=HYPERLINK("http://x";"é")')
        self.loan(self.member_token, item)
        self.loan(self.member(self.admin, "+cmd@alpha.example.org"), item)
        status, headers, content = self.raw("GET", "/export.csv", self.admin)
        self.assertEqual(status, 200)
        self.assertIn("text/csv", headers["Content-Type"])
        self.assertTrue(content.startswith(b"\xef\xbb\xbf"))
        rows = list(csv.reader(io.StringIO(content.decode("utf-8-sig"), newline=""), delimiter=";"))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[1][1], '\'=HYPERLINK("http://x";"é")')
        self.assertEqual(rows[2][3], "'+cmd@alpha.example.org")

    def test_database_itself_refuses_cross_association_links(self):
        self.association("beta")
        item = self.item(self.admin)
        with closing(db.connect(self.db_path)) as conn, self.assertRaises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO loans (association_id, item_id, requester_id, quantity,"
                         " start_date, end_date, created_at) VALUES (2, ?, 3, 1, 'a', 'b', 'c')",
                         (item,))
