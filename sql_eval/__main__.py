"""Command-line entry point for the payment ledger experiment."""

import argparse
import json

from . import run_demo


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit full evaluation records")
    args = parser.parse_args()
    results = run_demo()
    if args.json:
        print(json.dumps(results, indent=2))
        return
    for record in results:
        verdict = "PASS" if record["passed"] else "FAIL"
        print(f"{verdict}  {record['id']}")
        if not record["passed"]:
            print(f"      {record['reason']}")
    count = sum(record["passed"] for record in results)
    print(f"\n{count}/{len(results)} checks passed. The demo includes deliberate errors.")


if __name__ == "__main__":
    main()
