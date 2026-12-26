import unittest
from main import Wallet


class Ledger(unittest.TestCase):
    def setUp(self):
        self.w = Wallet()

    def test_duplicate(self):
        for _ in range(2):
            self.assertEqual(self.w.request("a", "books", 1000), "posted")
        self.assertEqual(len(self.w.history()), 1)
        with self.assertRaises(ValueError):
            self.w.request("a", "books", 1)

    def test_invalid(self):
        for value in [0, -1, 1.2, True]:
            with self.assertRaises(ValueError):
                self.w.request("a", "books", value)

    def test_recheck(self):
        self.assertEqual(self.w.request("a", "books", 5000), "pending")
        self.w.request("b", "hosting", 1)
        self.assertEqual(self.w.review("a", True), "denied")

    def test_unknown(self):
        self.assertEqual(self.w.request("a", "unknown", 1), "denied")

    def test_reject(self):
        self.w.request("a", "books", 2000)
        self.assertEqual(self.w.review("a", False), "rejected")
        with self.assertRaises(ValueError):
            self.w.review("a", True)

    def test_reset(self):
        self.w.today = lambda: "day1"
        self.w.request("a", "books", 5000)
        self.assertEqual(self.w.review("a", True), "posted")
        self.assertEqual(self.w.request("b", "books", 1), "denied")
        self.w.today = lambda: "day2"
        self.assertEqual(self.w.request("c", "books", 1), "posted")
