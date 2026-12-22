"""Regression tests for the scoring contract and the fixture design."""

from contextlib import closing
from dataclasses import replace
import json
from pathlib import Path
import sqlite3
import unittest

from sql_eval import run_demo
from sql_eval.cases import CASES
from sql_eval.runner import grade


class ReconciliationTests(unittest.TestCase):
    def reconcile(self, edge=False):
        directory = Path(__file__).parent
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript((directory / "ledger.sql").read_text(encoding="utf-8"))
            if edge:
                db.executescript((directory / "edge_cases.sql").read_text(encoding="utf-8"))
            db.row_factory = sqlite3.Row
            return db.execute((directory / "reconciliation.sql").read_text(encoding="utf-8")).fetchall()

    def test_base_running_balances(self):
        rows = self.reconcile()
        self.assertEqual(
            {r["payment_id"]: r["running_net_cents"] for r in rows},
            {1: 8000, 3: 10400, 5: 6500, 2: 10000},
        )

    def test_edge_one_row_per_settled_payment(self):
        rows = self.reconcile(edge=True)
        self.assertCountEqual([r["payment_id"] for r in rows], [1, 2, 3, 5, 6, 7])
        by_id = {r["payment_id"]: r for r in rows}
        self.assertEqual(by_id[1]["posted_refund_cents"], 4000)
        self.assertEqual(by_id[1]["net_cents"], 6000)
        self.assertEqual(by_id[7]["running_net_cents"], 8600)
        self.assertEqual(by_id[6]["running_net_cents"], 13000)


class LedgerTests(unittest.TestCase):
    def test_known_failures(self):
        records = run_demo()
        self.assertEqual(len(records), 12)
        self.assertEqual(len({r["id"] for r in records}), 12)
        self.assertEqual(
            {r["id"] for r in records if not r["passed"]},
            {"sql-net-edge-A", "sql-events-edge-B", "sql-month-edge-A"},
        )

    def test_double_count_is_exactly_one_payment(self):
        records = {r["id"]: r for r in run_demo()}
        wrong = records["sql-net-edge-A"]
        self.assertIn("Atlas | 18600", wrong["actual"])
        self.assertIn("Atlas | 8600", wrong["expected"])
        self.assertEqual(wrong["expected"], records["sql-net-edge-B"]["actual"])

    def test_repeatable_json(self):
        self.assertEqual(json.loads(json.dumps(run_demo())), run_demo())


class GraderTests(unittest.TestCase):
    def score(self, sql):
        # Inject small snapshots to exercise the grader apart from the ledger.
        case = replace(CASES[0], candidates={"A": sql}, diagnoses={})
        with closing(sqlite3.connect(":memory:")) as db:
            return grade(db, case, "base", "A")

    def test_unordered_rows(self):
        sql = "SELECT 'Birch' AS merchant, 10000 AS net_cents UNION ALL SELECT 'Atlas', 10400"
        self.assertTrue(self.score(sql)["passed"])

    def test_duplicate_rows(self):
        sql = """SELECT 'Atlas' AS merchant, 10400 AS net_cents
                 UNION ALL SELECT 'Birch', 10000 UNION ALL SELECT 'Birch', 10000"""
        self.assertFalse(self.score(sql)["passed"])

    def test_incorrect_alias(self):
        sql = "SELECT 'Atlas' AS shop, 10400 AS net_cents UNION ALL SELECT 'Birch', 10000"
        result = self.score(sql)
        self.assertFalse(result["passed"])
        self.assertIn("Column", result["reason"])

    def test_invalid_query(self):
        result = self.score("SELECT merchant FROM nonexistent")
        self.assertFalse(result["passed"])
        self.assertIn("execution failed", result["reason"])
