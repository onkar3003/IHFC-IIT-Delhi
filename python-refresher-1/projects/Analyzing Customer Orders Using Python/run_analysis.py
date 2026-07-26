#!/usr/bin/env python3
"""
run_analysis.py
Command-line entry point for the customer order analysis.

Usage:
    python3 run_analysis.py                     # runs on the bundled sample dataset
    python3 run_analysis.py --csv my_orders.csv  # runs on YOUR dataset
    python3 run_analysis.py --json my_orders.json
    python3 run_analysis.py --csv orders.csv --high 200 --moderate 75   # custom thresholds

CSV format required:
    customer,product,price,category
    Alice,Laptop,800,Electronics
    ...

JSON format required (either shape):
    [{"customer": "Alice", "product": "Laptop", "price": 800, "category": "Electronics"}, ...]
    [["Alice", "Laptop", 800, "Electronics"], ...]
"""

import argparse
import sys
import order_analysis as oa
import report


SAMPLE_ORDERS = [
    ("Alice", "Laptop", 800, "Electronics"),
    ("Alice", "Headphones", 50, "Electronics"),
    ("Alice", "Jacket", 90, "Clothing"),
    ("Bob", "T-Shirt", 20, "Clothing"),
    ("Bob", "Jeans", 40, "Clothing"),
    ("Charlie", "Blender", 60, "Home Essentials"),
    ("Diana", "Jacket", 90, "Clothing"),
    ("Diana", "Mixer", 45, "Home Essentials"),
    ("Ethan", "Phone", 500, "Electronics"),
    ("Ethan", "T-Shirt", 20, "Clothing"),
    ("Fiona", "Mixer", 45, "Home Essentials"),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze customer orders from any dataset.")
    parser.add_argument("--csv", help="Path to a CSV file (customer,product,price,category)")
    parser.add_argument("--json", help="Path to a JSON file of orders")
    parser.add_argument("--high", type=float, default=100, help="High-value threshold (default 100)")
    parser.add_argument("--moderate", type=float, default=50, help="Moderate-value threshold (default 50)")
    args = parser.parse_args()

    try:
        if args.csv:
            orders = oa.load_orders_from_csv(args.csv)
        elif args.json:
            orders = oa.load_orders_from_json(args.json)
        else:
            orders = oa.validate_orders(SAMPLE_ORDERS)
    except (ValueError, FileNotFoundError) as exc:
        print(f"Error loading orders: {exc}", file=sys.stderr)
        return 1

    if not orders:
        print("No orders to analyze.", file=sys.stderr)
        return 1

    report.print_report(orders, high_threshold=args.high, moderate_threshold=args.moderate)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
