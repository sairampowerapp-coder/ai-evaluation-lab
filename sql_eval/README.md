# Payment reconciliation and text-to-SQL evaluation

A checkout team asks how much each merchant collected after refunds. Both SQL
answers pass a simple test. Once one customer receives a second refund, one
answer overstates the total by **10,000 cents**.

This experiment runs six hand-written SQL snapshots against two synthetic
SQLite databases. The examples simulate answers to three prompts. No API
key, model download or customer data is required.

## Try the SQL in SQLite

Open a fresh database and run [ledger.sql](ledger.sql), then
[edge_cases.sql](edge_cases.sql) and finally [reconciliation.sql](reconciliation.sql).
The query groups posted refunds by payment before joining. A window function
then calculates a separate running balance for each merchant.

| Merchant | Settled payments | Gross cents | Posted refunds | Final net cents |
| --- | ---: | ---: | ---: | ---: |
| Atlas | 3 | 12,900 | 4,300 | 8,600 |
| Birch | 3 | 13,500 | 500 | 13,000 |

Balances follow payment settlement order. The ledger has no refund timestamps,
so these figures show the current net value of each payment in settlement order.

## Run from the repository root

```sh
python -m sql_eval
python -m sql_eval --json
python -m unittest discover -s sql_eval -v
```

Python 3.10+ with SQLite is sufficient. On Windows, `py` can replace `python`.
The demo prints three deliberate failures. The unit tests verify exactly which
answers fail and exit with an error if the behaviour changes.

## What the second ledger catches

| Question | Base ledger | Edge ledger | Defect revealed |
| --- | --- | --- | --- |
| Net collections | A and B pass | B passes | A repeats the payment once per refund. |
| Repeated refunds | A and B pass | A passes | B collapses two equal refunds using `DISTINCT`. |
| Month-end cutoff | A and B pass | B passes | A includes a payment made at midnight on 1 January. |

For Atlas, the edge ledger contains **12,900** settled cents across three
payments. Posted refunds total **4,300** cents. The expected net is **8,600**
cents. Candidate A joins payment 1 to refunds 101 and 105, so it reports
**18,600** cents. Candidate B first groups the refunds by payment ID.

## Evaluation method

1. Load [the base ledger](ledger.sql) into memory. For the second run also
   apply [the edge cases](edge_cases.sql).
2. Run each [candidate query](cases.py) with SQLite query-only mode enabled.
3. Compare the column names and order with the prompt. Compare row values as
   a multiset using Python's `Counter` so duplicates count and row order is
   irrelevant. All monetary inputs use integer cents.
4. Inspect expected and actual rows in the JSON output. The grader computes
   the verdict from execution results. The explanations for known mistakes
   are hand-written review notes.

The 9/12 result describes this fixture set alone. Query-only mode helps guard
against accidental changes to the ledger. Run only trusted snapshots here.
To extend the suite, add a case with independently calculated results for both
ledgers and update [the regression tests](test_runner.py).
