import argparse
import sqlite3
from datetime import datetime, timezone


class Wallet:
    def __init__(self, path=":memory:", today=None):
        self.db = sqlite3.connect(path, isolation_level="IMMEDIATE")
        self.today = today or (lambda: datetime.now(timezone.utc).date().isoformat())
        self.db.execute("""CREATE TABLE IF NOT EXISTS ledger
            (id TEXT PRIMARY KEY, shop TEXT, cents INTEGER, day TEXT, status TEXT)""")

    def request(self, key, shop, cents):
        if not key.strip() or type(cents) is not int or not 0 < cents <= 10**9:
            raise ValueError("Use a unique ID and positive integer cents")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            prior = self.db.execute("SELECT shop,cents,status FROM ledger WHERE id=?",
                                    (key,)).fetchone()
            if prior:
                if prior[:2] != (shop, cents):
                    raise ValueError("ID already bound to a different request")
                return prior[2]
            day = self.today()
            if shop not in {"hosting", "books"} or cents > 5000:
                status = "denied"
            elif cents > 1000:
                status = "pending"
            else:
                status = self._budget(day, cents)
            self.db.execute("INSERT INTO ledger VALUES (?,?,?,?,?)",
                            (key, shop, cents, day, status))
            return status

    def _budget(self, day, cents):
        spent = self.db.execute("""SELECT COALESCE(SUM(cents),0) FROM ledger
            WHERE day=? AND status='posted'""", (day,)).fetchone()[0]
        return "posted" if spent + cents <= 5000 else "denied"

    def review(self, key, approve):
        if type(approve) is not bool:
            raise ValueError("Explicit decision required")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute("SELECT cents FROM ledger WHERE id=? AND status='pending'",
                                  (key,)).fetchone()
            if not row:
                raise ValueError("No pending request")
            day = self.today()
            result = self._budget(day, row[0]) if approve else "rejected"
            self.db.execute("UPDATE ledger SET day=?,status=? WHERE id=?", (day, result, key))
            return result

    def history(self):
        return list(self.db.execute("SELECT * FROM ledger ORDER BY rowid"))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="wallet.db")
    sub = p.add_subparsers(dest="action")
    req = sub.add_parser("request")
    req.add_argument("key")
    req.add_argument("shop")
    req.add_argument("cents", type=int)
    sub.add_parser("review")
    sub.add_parser("history")
    a = p.parse_args()
    if a.action is None:
        demo = Wallet()
        print(demo.request("A", "hosting", 500))
        print(demo.request("B", "books", 4800))
        print("After simulated approval:", demo.review("B", True))
        print(demo.request("C", "other", 100))
    else:
        wallet = Wallet(a.db)
        if a.action == "request":
            print(wallet.request(a.key, a.shop, a.cents))
        elif a.action == "history":
            for row in wallet.history():
                print(row)
        else:
            for key, shop, cents, day, status in wallet.history():
                if status == "pending":
                    decision = input(f"{key!r} {shop} {cents} cents [approve/reject/skip] ")
                    if decision in ("approve", "reject"):
                        print(wallet.review(key, decision == "approve"))
