# Customer Order Analysis — Robust, Testable Version

## Files

| File | Purpose |
|---|---|
| `order_analysis.py` | Core library. Pure functions only — no `print`, no hardcoded data. Works with **any** dataset you pass in. |
| `report.py` | Console report layer. All `print()` calls live here, separate from the logic. |
| `run_analysis.py` | CLI. Run on the bundled sample, or point it at your own CSV/JSON file. |
| `test_order_analysis.py` | 49 unit tests (stdlib `unittest`, zero dependencies) covering normal cases, boundaries, and bad input. |

## Quick start

```bash
# Run on the bundled 6-customer sample
python3 run_analysis.py

# Run on YOUR data
python3 run_analysis.py --csv my_orders.csv
python3 run_analysis.py --json my_orders.json

# Change the business rule (defaults: high=100, moderate=50)
python3 run_analysis.py --csv my_orders.csv --high 500 --moderate 150

# Run the test suite
python3 -m unittest test_order_analysis.py -v
```

**CSV format** (header required): `customer,product,price,category`
**JSON format**: either `[{"customer":.., "product":.., "price":.., "category":..}, ...]`
or `[["Alice","Laptop",800,"Electronics"], ...]`

## Why this structure is "robust"

- **No hardcoded data in the logic layer.** Every function in `order_analysis.py` takes `orders` as a parameter. The sample dataset only exists in `run_analysis.py` as a fallback default.
- **Input validation up front.** `validate_orders()` rejects malformed records (wrong field count, empty names, negative/non-numeric prices) with a specific, indexed error message instead of letting bad data silently corrupt totals.
- **Pure functions, no side effects.** Calculation functions never print or touch the filesystem — they take data in, return data out. This is what makes them trivially unit-testable and safe to reuse in a script, a web API, or a notebook.
- **Deterministic output.** Ties in "top N spenders" are broken alphabetically so results are reproducible, not dependent on dict/set iteration order.
- **Configurable thresholds.** `classify_customer()` takes `high_threshold`/`moderate_threshold` as parameters (default 100/50 per the brief), so the same function supports any business rule.

## Testing thoroughly

`python3 -m unittest test_order_analysis.py -v` runs 49 tests across:

- **Validation** — empty/whitespace names, negative price, non-numeric price, wrong field count, zero price (valid), whitespace trimming, string→float coercion.
- **Every task (1–5)** — normal cases plus empty-input behavior for each function.
- **Boundaries** — spend of exactly $49.99 / $50 / $100 / $100.01 against the classification rule.
- **Ties** — three customers with identical spend, checked for deterministic ordering.
- **Set operations** — customers with zero, one, and multiple categories; category intersection with no overlap.
- **File loaders** — valid CSV, CSV missing required columns, JSON object-list and array-list formats.
- **A second, unrelated dataset** (different names, categories, currency scale) to prove nothing is hardcoded.

Run with a coverage tool if you have one installed locally:
```bash
pip install coverage
coverage run -m unittest test_order_analysis.py
coverage report -m
```

## Using this with LeetCode / HackerRank-style graders

Those platforms typically give you a function signature and hidden test cases that call it directly — they don't execute your `print()` statements or `main()`. Because `order_analysis.py` already separates pure logic from I/O, you can paste any single function (e.g. `classify_customer`, `get_top_n_customers`, `get_customers_in_both_categories`) straight into a grader's function stub with no changes:

- Each function has a **single clear input → output contract** (typed, documented in the docstring) — exactly the shape those platforms expect.
- No `print`, no `input()`, no reliance on global state — so a grader calling the function with its own hidden test data will behave identically to how it behaves here.
- `test_order_analysis.py` doubles as a set of example test cases — HackerRank's "custom testing" and LeetCode's "testcase" panels accept the same input/expected-output pairs used here (e.g. `classify_customer(75) -> "Moderate buyer"`, `get_top_n_customers({"A":100,"B":100}, 2) -> [("A",100),("B",100)]`).
- If a specific platform requires a single-file submission, concatenate `order_analysis.py`'s relevant functions into one file — there are no external dependencies (only the standard library: `collections`, `typing`, `csv`, `json`) so nothing is lost in the copy.
