import os
import random
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
import socket
from contextlib import closing
from pathlib import Path

from materiel import database
from materiel.loans import peak_usage
from materiel.security import RateLimiter, hash_password, verify_password


class PeakUsageTests(unittest.TestCase):
    def test_matches_day_by_day_count(self):
        rng = random.Random(1)
        day = "2030-01-{:02d}".format
        for _ in range(2000):
            loans = []
            for _ in range(rng.randrange(7)):
                a, b = sorted(rng.choices(range(1, 13), k=2))
                loans.append((rng.randint(1, 4), day(a), day(b)))
            a, b = sorted(rng.choices(range(1, 13), k=2))
            expected = max(sum(q for q, s, e in loans if s <= day(d) <= e) for d in range(a, b + 1))
            self.assertEqual(peak_usage(loans, day(a), day(b)), expected, (loans, a, b))


class SecurityTests(unittest.TestCase):
    def test_password_hash(self):
        stored = hash_password("motdepasse")
        self.assertTrue(verify_password("motdepasse", stored))
        self.assertFalse(verify_password("autre", stored))
        self.assertFalse(verify_password("motdepasse", None))
        self.assertNotEqual(stored, hash_password("motdepasse"))

    def test_rate_limiter_window(self):
        now = [0]
        limiter = RateLimiter(clock=lambda: now[0])
        self.assertEqual([limiter.hit("k", 2, 10) for _ in range(3)], [0, 0, 10])
        now[0] = 10
        self.assertEqual(limiter.hit("k", 2, 10), 0)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = os.path.join(directory.name, "t.db")

    def test_initialize_is_repeatable_and_refuses_newer_schema(self):
        database.initialize(self.path)
        database.initialize(self.path)
        with closing(sqlite3.connect(self.path)) as conn:
            conn.execute("PRAGMA user_version = 99")
        with self.assertRaises(database.SchemaError):
            database.initialize(self.path)

    def test_schema_refuses_cross_association_loan(self):
        database.initialize(self.path)
        with closing(database.connect(self.path)) as conn:
            for n in (1, 2):
                conn.execute("INSERT INTO associations VALUES (?, 'A', '')", (n,))
                conn.execute("INSERT INTO users VALUES (?, ?, ?, '', 'admin', '')", (n, n, f"{n}"))
                conn.execute("INSERT INTO items VALUES (?, ?, 'T', 1, '')", (n, n))
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("INSERT INTO loans (association_id, item_id, requester_id, quantity,"
                             " start_date, end_date, created_at) VALUES (1, 2, 1, 1, 'a', 'b', '')")


class CommandLineTests(unittest.TestCase):
    def test_documented_command_starts_the_service(self):
        root = Path(__file__).resolve().parent.parent
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        with tempfile.TemporaryDirectory() as directory:
            process = subprocess.Popen(
                [sys.executable, str(root / "server.py"), "--port", str(port),
                 "--db", os.path.join(directory, "cli.db")],
                stderr=subprocess.DEVNULL)
            try:
                for _ in range(100):
                    try:
                        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health") as r:
                            self.assertEqual(r.status, 200)
                        break
                    except OSError:
                        time.sleep(0.1)
                else:
                    self.fail("le serveur ne répond pas")
            finally:
                process.terminate()
                process.wait(10)


if __name__ == "__main__":
    unittest.main()
