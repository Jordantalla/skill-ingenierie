import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

from pret import loans
from pret.loans import peak_usage
from tests.support import ApiTestCase


class PeakUsageTest(unittest.TestCase):
    def test_peak(self):
        cases = [
            ([], 0),
            ([("01", "03", 2), ("04", "05", 3)], 3),  # successifs : pas d'addition
            ([("01", "03", 2), ("03", "05", 3)], 5),  # même jour de retour et de départ
            ([("01", "09", 1), ("02", "03", 2), ("05", "06", 4)], 5),
        ]
        for periods, expected in cases:
            with self.subTest(periods=periods):
                self.assertEqual(peak_usage(periods), expected)


class LoanTest(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.admin = self.association("alpha")
        self.alice = self.member(self.admin, "alice@alpha.example")
        self.item_id = self.item(self.admin, quantity=5)

    def approved(self, quantity, start, end):
        loan_id = self.loan(self.alice, self.item_id, quantity, start, end)
        self.act(self.admin, loan_id, "approve")
        return loan_id

    def test_lifecycle(self):
        loan_id = self.loan(self.alice, self.item_id, 2)
        loan = self.call("GET", f"/loans/{loan_id}", token=self.alice, expect=200)
        self.assertEqual(
            (loan["item_id"], loan["quantity"], loan["start"], loan["end"], loan["status"]),
            (self.item_id, 2, "2030-06-10", "2030-06-12", "pending"),
        )
        self.assertEqual(
            self.act(self.admin, loan_id, "approve"), {"id": loan_id, "status": "approved"}
        )
        for action in ("approve", "reject"):
            self.act(self.admin, loan_id, action, expect=409)
        self.assertEqual(self.act(self.alice, loan_id, "cancel")["status"], "cancelled")
        self.act(self.alice, loan_id, "cancel", expect=409)
        self.act(self.admin, loan_id, "approve", expect=409)

    def test_rejected_is_final(self):
        loan_id = self.loan(self.alice, self.item_id)
        self.assertEqual(self.act(self.admin, loan_id, "reject")["status"], "rejected")
        self.act(self.admin, loan_id, "approve", expect=409)
        self.act(self.alice, loan_id, "cancel", expect=409)

    def test_admin_cannot_approve_own_loan(self):
        loan_id = self.loan(self.admin, self.item_id)
        self.act(self.admin, loan_id, "approve", expect=403)
        second = self.member(self.admin, "second@alpha.example", "admin")
        self.act(second, loan_id, "approve")

    def test_bounds_are_inclusive(self):
        self.approved(3, "2030-06-10", "2030-06-12")
        same_day = self.loan(self.alice, self.item_id, 3, "2030-06-12", "2030-06-14")
        self.act(self.admin, same_day, "approve", expect=409)
        self.approved(3, "2030-06-13", "2030-06-14")

    def test_successive_loans_share_the_same_stock(self):
        self.approved(3, "2030-06-01", "2030-06-05")
        self.approved(3, "2030-06-06", "2030-06-10")
        self.approved(2, "2030-06-01", "2030-06-10")
        too_much = self.loan(self.alice, self.item_id, 1, "2030-06-05", "2030-06-06")
        self.act(self.admin, too_much, "approve", expect=409)

    def test_peak_outside_requested_period_is_ignored(self):
        self.approved(2, "2030-06-01", "2030-06-10")
        self.approved(3, "2030-06-01", "2030-06-04")
        self.approved(3, "2030-06-05", "2030-06-10")

    def test_cancelling_frees_stock(self):
        first = self.approved(5, "2030-06-10", "2030-06-12")
        second = self.loan(self.alice, self.item_id, 5)
        self.act(self.admin, second, "approve", expect=409)
        self.act(self.alice, first, "cancel")
        self.act(self.admin, second, "approve")

    def test_concurrent_approvals_never_overbook(self):
        ids = [self.loan(self.alice, self.item_id, 2) for _ in range(6)]
        check = loans._check_available

        def slow_check(*args):
            check(*args)
            time.sleep(0.1)  # force le chevauchement entre contrôle et écriture

        with (
            mock.patch.object(loans, "_check_available", slow_check),
            ThreadPoolExecutor(6) as pool,
        ):
            statuses = list(
                pool.map(
                    lambda i: self.raw("POST", f"/loans/{i}/approve", token=self.admin)[0], ids
                )
            )
        self.assertEqual(sorted(statuses), [200] * 2 + [409] * 4)
