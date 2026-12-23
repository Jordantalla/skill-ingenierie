import unittest

from pret.errors import TooManyRequests
from pret.export import loans_csv
from pret.lending import peak_usage
from pret.security import RateLimiter, hash_password, verify_password


class PeakUsageTest(unittest.TestCase):
    def test_successive_loans_reuse_the_same_units(self):
        loans = [(3, "2030-01-01", "2030-01-03"), (3, "2030-01-04", "2030-01-06")]
        self.assertEqual(peak_usage(loans, "2030-01-01", "2030-01-06"), 3)

    def test_bounds_are_inclusive(self):
        loans = [(3, "2030-01-01", "2030-01-03"), (2, "2030-01-03", "2030-01-06")]
        self.assertEqual(peak_usage(loans, "2030-01-02", "2030-01-05"), 5)

    def test_nothing_booked(self):
        self.assertEqual(peak_usage([], "2030-01-01", "2030-01-01"), 0)


class SecurityTest(unittest.TestCase):
    def test_password_hash(self):
        stored = hash_password("mot de passe é")
        self.assertNotIn("mot de passe", stored)
        self.assertTrue(verify_password("mot de passe é", stored))
        self.assertFalse(verify_password("autre", stored))

    def test_rate_limit_window_and_undo(self):
        now = [0.0]
        limiter = RateLimiter(clock=lambda: now[0])
        rules = [("k", 2, 60)]
        limiter.hit(rules)
        limiter.hit(rules)
        with self.assertRaises(TooManyRequests):
            limiter.hit(rules)
        limiter.undo(rules)
        limiter.hit(rules)
        now[0] = 61
        limiter.hit(rules)


class ExportTest(unittest.TestCase):
    def test_formulas_are_neutralised(self):
        loan = dict.fromkeys(["id", "quantity", "start", "end", "status", "created_at",
                              "decided_by_email", "decided_at"])
        for name in ("=1+1", "+1", "-1", "@SUM(A1)", "=1"):
            text = loans_csv([loan | {"item_name": name, "user_email": "a@b.fr"}])
            self.assertIn(f";'{name};", text.decode("utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
