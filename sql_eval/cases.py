"""Hand-written candidate snapshots and independently calculated expected results."""

from dataclasses import dataclass

Rows = tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class Case:
    key: str
    title: str
    prompt: str
    columns: tuple[str, str]
    expected: dict[str, Rows]
    candidates: dict[str, str]
    diagnoses: dict[tuple[str, str], str]


CASES = (
    Case(
        key="net",
        title="Net collections",
        prompt=(
            "For each merchant, return total settled payments less posted refunds "
            "across the entire ledger. Include payments with no refunds. "
            "Return merchant and net_cents."
        ),
        columns=("merchant", "net_cents"),
        expected={
            "base": (("Atlas", 10400), ("Birch", 10000)),
            "edge": (("Atlas", 8600), ("Birch", 13000)),
        },
        candidates={
            "A": """SELECT p.merchant,
       SUM(p.amount_cents) - COALESCE(SUM(r.amount_cents), 0) AS net_cents
FROM payments p
LEFT JOIN refunds r ON r.payment_id = p.id AND r.status = 'posted'
WHERE p.status = 'settled'
GROUP BY p.merchant""",
            "B": """WITH posted AS (
    SELECT payment_id, SUM(amount_cents) AS refunded
    FROM refunds WHERE status = 'posted'
    GROUP BY payment_id
)
SELECT p.merchant,
       SUM(p.amount_cents - COALESCE(r.refunded, 0)) AS net_cents
FROM payments p
LEFT JOIN posted r ON r.payment_id = p.id
WHERE p.status = 'settled'
GROUP BY p.merchant""",
        },
        diagnoses={
            ("edge", "A"): "Payment 1 has two posted refunds. The raw join counts "
            "its 10,000 cents twice. Sum refunds by payment before joining.",
        },
    ),
    Case(
        key="events",
        title="Repeated refunds",
        prompt=(
            "List each posted refund against a settled payment. Keep a row for "
            "every event, even if amounts match. Return merchant and refund_cents."
        ),
        columns=("merchant", "refund_cents"),
        expected={
            "base": (("Atlas", 2000), ("Birch", 500)),
            "edge": (("Atlas", 2000), ("Atlas", 2000), ("Birch", 500), ("Atlas", 300)),
        },
        candidates={
            "A": """SELECT p.merchant, r.amount_cents AS refund_cents
FROM refunds r JOIN payments p ON r.payment_id = p.id
WHERE r.status = 'posted' AND p.status = 'settled'""",
            "B": """SELECT DISTINCT p.merchant, r.amount_cents AS refund_cents
FROM refunds r JOIN payments p ON r.payment_id = p.id
WHERE r.status = 'posted' AND p.status = 'settled'""",
        },
        diagnoses={
            ("edge", "B"): "Refunds 101 and 105 each returned 2,000 cents on "
            "payment 1. DISTINCT drops one event. Check the refund IDs before "
            "projecting the two columns.",
        },
    ),
    Case(
        key="month",
        title="Month-end cutoff",
        prompt=(
            "Report gross settled payments by merchant for December 2025 in UTC, "
            "before refunds. Return merchant and gross_cents."
        ),
        columns=("merchant", "gross_cents"),
        expected={
            "base": (("Atlas", 12400), ("Birch", 4000)),
            "edge": (("Atlas", 12900), ("Birch", 4000)),
        },
        candidates={
            "A": """SELECT merchant, SUM(amount_cents) AS gross_cents
FROM payments
WHERE status = 'settled'
  AND settled_at BETWEEN '2025-12-01 00:00:00' AND '2026-01-01 00:00:00'
GROUP BY merchant""",
            "B": """SELECT merchant, SUM(amount_cents) AS gross_cents
FROM payments
WHERE status = 'settled'
  AND settled_at >= '2025-12-01 00:00:00'
  AND settled_at <  '2026-01-01 00:00:00'
GROUP BY merchant""",
        },
        diagnoses={
            ("edge", "A"): "BETWEEN includes both endpoints, admitting Birch "
            "payment 6 at midnight on 1 January. Use an exclusive upper bound.",
        },
    ),
)
