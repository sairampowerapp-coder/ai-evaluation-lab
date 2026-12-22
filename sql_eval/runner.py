"""Run the same SQL against both ledgers, checking column order and row counts."""

from collections import Counter
from contextlib import closing
from pathlib import Path
import sqlite3

from .cases import CASES, Case, Rows

HERE = Path(__file__).parent
FIXTURES = {"base": ("ledger.sql",), "edge": ("ledger.sql", "edge_cases.sql")}


def _table(columns: tuple[str, ...], rows: Rows) -> str:
    # Only presentation is sorted. Two rows with equal values remain distinct.
    lines = [" | ".join(columns)]
    lines.extend(sorted(" | ".join(map(str, row)) for row in rows))
    return "\n".join(lines)


def grade(db: sqlite3.Connection, case: Case, fixture: str, candidate: str) -> dict:
    """Score one trusted snapshot. SQL errors count as failures, never empty answers."""
    expected = case.expected[fixture]
    sql = case.candidates[candidate]
    passed = False
    try:
        cursor = db.execute(sql)
        columns = tuple(field[0] for field in cursor.description or ())
        rows = tuple(cursor.fetchall())
        actual = _table(columns, rows)
        if columns != case.columns:
            reason = "Column names or order differ. Check the SELECT list and aliases."
        elif Counter(rows) != Counter(expected):
            reason = case.diagnoses.get(
                (fixture, candidate),
                "Rows differ. Compare returned values and counts with the expected ledger.",
            )
        else:
            passed = True
            reason = "Column names, values and duplicate counts match on this ledger."
    except sqlite3.Error as error:
        actual = str(error)
        reason = "SQL execution failed. Check table names, columns and SQLite syntax."
    return {
        "id": f"sql-{case.key}-{fixture}-{candidate}",
        "task": case.key,
        "fixture": fixture,
        "title": f"{case.title} · {fixture} ledger",
        "prompt": case.prompt,
        "candidate": candidate,
        "passed": passed,
        "expected": _table(case.columns, expected),
        "actual": actual,
        "reason": reason,
        "detail": sql,
    }


def run_demo() -> list[dict]:
    """Return one JSON-compatible record per fixture, prompt and candidate."""
    results = []
    for fixture, scripts in FIXTURES.items():
        with closing(sqlite3.connect(":memory:")) as db:
            for script in scripts:
                db.executescript((HERE / script).read_text(encoding="utf-8"))
            db.execute("PRAGMA query_only = ON")
            for case in CASES:
                for candidate in case.candidates:
                    results.append(grade(db, case, fixture, candidate))
    return results
