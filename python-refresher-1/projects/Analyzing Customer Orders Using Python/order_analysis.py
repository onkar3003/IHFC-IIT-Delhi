"""
order_analysis.py
Reusable, dataset-agnostic customer order analysis library.

Every function here works with ANY list of orders you pass in -- there is
no hardcoded sample data in this module. Each function is small, pure
(no printing, no global state, no file I/O in the calculation functions),
and independently unit-testable -- so individual functions can be dropped
into an automated grader (HackerRank/LeetCode-style function signatures,
pytest, unittest, CI pipelines) and tested in isolation.

Order record schema
--------------------
Each order is a 4-item tuple: (customer, product, price, category)
    customer  : str   - customer name (non-empty)
    product   : str   - product name (non-empty)
    price     : float - price paid (must be >= 0)
    category  : str   - product category (non-empty)

Use load_orders_from_csv() / load_orders_from_json() to turn an external
file into this tuple format, or build the tuples yourself.
"""

from __future__ import annotations
from collections import defaultdict
from typing import Iterable, Sequence, Tuple, Dict, List, Set, Any
import csv
import json

Order = Tuple[str, str, float, str]


# ---------------------------------------------------------------------------
# Validation -- fail fast and loudly on malformed data
# ---------------------------------------------------------------------------

def validate_orders(orders: Iterable[Any]) -> List[Order]:
    """Validate and normalize a collection of orders into clean tuples.

    Raises ValueError (with the offending index) on malformed records
    instead of silently corrupting downstream calculations. Whitespace
    is stripped and price is coerced to float.
    """
    cleaned: List[Order] = []
    for i, order in enumerate(orders):
        if order is None or len(order) != 4:
            raise ValueError(
                f"Order at index {i} must have exactly 4 fields "
                f"(customer, product, price, category); got {order!r}"
            )
        customer, product, price, category = order
        if not isinstance(customer, str) or not customer.strip():
            raise ValueError(f"Order at index {i} has an invalid customer name: {customer!r}")
        if not isinstance(product, str) or not product.strip():
            raise ValueError(f"Order at index {i} has an invalid product name: {product!r}")
        if not isinstance(category, str) or not category.strip():
            raise ValueError(f"Order at index {i} has an invalid category: {category!r}")
        try:
            price_f = float(price)
        except (TypeError, ValueError):
            raise ValueError(f"Order at index {i} has a non-numeric price: {price!r}")
        if price_f < 0:
            raise ValueError(f"Order at index {i} has a negative price: {price_f!r}")
        cleaned.append((customer.strip(), product.strip(), price_f, category.strip()))
    return cleaned


# ---------------------------------------------------------------------------
# Task 1: storage helpers
# ---------------------------------------------------------------------------

def get_customer_list(orders: Sequence[Order]) -> List[str]:
    """Unique customer names, in first-seen order. Empty input -> []."""
    seen: List[str] = []
    seen_set: Set[str] = set()
    for customer, *_ in orders:
        if customer not in seen_set:
            seen_set.add(customer)
            seen.append(customer)
    return seen


def build_customer_orders_map(orders: Sequence[Order]) -> Dict[str, List[str]]:
    """customer -> list of products ordered, in purchase order."""
    result: Dict[str, List[str]] = defaultdict(list)
    for customer, product, _price, _category in orders:
        result[customer].append(product)
    return dict(result)


# ---------------------------------------------------------------------------
# Task 2: product / category classification
# ---------------------------------------------------------------------------

def build_product_category_map(orders: Sequence[Order]) -> Dict[str, str]:
    """product -> category.

    If the same product name legitimately appears under two categories in
    dirty data, the LAST occurrence in the input wins. This is documented
    behavior, not a silent bug.
    """
    mapping: Dict[str, str] = {}
    for _customer, product, _price, category in orders:
        mapping[product] = category
    return mapping


def get_unique_categories(orders: Sequence[Order]) -> Set[str]:
    return {category for *_, category in orders}


# ---------------------------------------------------------------------------
# Task 3: spending totals & classification
# ---------------------------------------------------------------------------

def calculate_customer_spending(orders: Sequence[Order]) -> Dict[str, float]:
    spending: Dict[str, float] = defaultdict(float)
    for customer, _product, price, _category in orders:
        spending[customer] += price
    return dict(spending)


def classify_customer(
    total_spent: float,
    high_threshold: float = 100,
    moderate_threshold: float = 50,
) -> str:
    """Classify a single spend total.

    Rules (matching the project brief, but configurable for reuse):
        total_spent >  high_threshold                       -> High-value buyer
        moderate_threshold <= total_spent <= high_threshold  -> Moderate buyer
        total_spent <  moderate_threshold                    -> Low-value buyer
    """
    if total_spent > high_threshold:
        return "High-value buyer"
    if total_spent >= moderate_threshold:
        return "Moderate buyer"
    return "Low-value buyer"


def classify_all_customers(spending: Dict[str, float], **kwargs) -> Dict[str, str]:
    return {customer: classify_customer(total, **kwargs) for customer, total in spending.items()}


# ---------------------------------------------------------------------------
# Task 4: business insights
# ---------------------------------------------------------------------------

def calculate_category_revenue(orders: Sequence[Order]) -> Dict[str, float]:
    revenue: Dict[str, float] = defaultdict(float)
    for _customer, _product, price, category in orders:
        revenue[category] += price
    return dict(revenue)


def get_unique_products(orders: Sequence[Order]) -> Set[str]:
    return {product for _customer, product, _price, _category in orders}


def get_customers_by_category(orders: Sequence[Order], category: str) -> List[str]:
    """Customers who bought from `category`. De-duplicated, order preserved."""
    seen: List[str] = []
    seen_set: Set[str] = set()
    for customer, _product, _price, cat in orders:
        if cat == category and customer not in seen_set:
            seen_set.add(customer)
            seen.append(customer)
    return seen


def get_top_n_customers(spending: Dict[str, float], n: int = 3) -> List[Tuple[str, float]]:
    """Top N spenders, highest first.

    Ties are broken alphabetically by customer name so the result is
    deterministic and reproducible in tests -- Python's sort on (spend,
    name) with mixed types would otherwise be ambiguous.
    """
    if n < 0:
        raise ValueError("n must be >= 0")
    return sorted(spending.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


# ---------------------------------------------------------------------------
# Task 5: per-customer summary & set operations
# ---------------------------------------------------------------------------

def get_customer_categories(orders: Sequence[Order]) -> Dict[str, Set[str]]:
    """customer -> set of distinct categories they've purchased from."""
    result: Dict[str, Set[str]] = defaultdict(set)
    for customer, _product, _price, category in orders:
        result[customer].add(category)
    return dict(result)


def get_multi_category_customers(orders: Sequence[Order]) -> Set[str]:
    cats = get_customer_categories(orders)
    return {customer for customer, c in cats.items() if len(c) > 1}


def get_customers_in_both_categories(
    orders: Sequence[Order], category_a: str, category_b: str
) -> Set[str]:
    """Set intersection: customers who bought from BOTH categories."""
    a = set(get_customers_by_category(orders, category_a))
    b = set(get_customers_by_category(orders, category_b))
    return a & b


def build_summary(orders: Sequence[Order], **classify_kwargs) -> Dict[str, Any]:
    """One-call convenience wrapper. Validates input, then returns every
    metric as a dict -- handy for a report layer, a JSON API response, or
    a single assertion in a test."""
    orders = validate_orders(orders)
    spending = calculate_customer_spending(orders)
    return {
        "customers": get_customer_list(orders),
        "customer_orders": build_customer_orders_map(orders),
        "product_category": build_product_category_map(orders),
        "categories": get_unique_categories(orders),
        "spending": spending,
        "classification": classify_all_customers(spending, **classify_kwargs),
        "category_revenue": calculate_category_revenue(orders),
        "unique_products": get_unique_products(orders),
        "customer_categories": get_customer_categories(orders),
        "multi_category_customers": get_multi_category_customers(orders),
        "top_customers": get_top_n_customers(spending, 3),
    }


# ---------------------------------------------------------------------------
# Loaders -- plug in ANY dataset, not just a hardcoded sample
# ---------------------------------------------------------------------------

def load_orders_from_csv(path: str) -> List[Order]:
    """Load orders from a CSV file with header: customer,product,price,category"""
    orders: List[Any] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"customer", "product", "price", "category"}
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError(f"CSV must contain columns {sorted(required)}; found {reader.fieldnames}")
        for row in reader:
            orders.append((row["customer"], row["product"], row["price"], row["category"]))
    return validate_orders(orders)


def load_orders_from_json(path: str) -> List[Order]:
    """Load orders from a JSON file. Accepts either:
      - a list of [customer, product, price, category] arrays, or
      - a list of {"customer":.., "product":.., "price":.., "category":..} objects
    """
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    orders: List[Any] = []
    for item in data:
        if isinstance(item, dict):
            orders.append((item.get("customer"), item.get("product"), item.get("price"), item.get("category")))
        else:
            orders.append(tuple(item))
    return validate_orders(orders)
