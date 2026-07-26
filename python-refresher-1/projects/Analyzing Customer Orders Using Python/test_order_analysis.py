"""
test_order_analysis.py
Unit tests for order_analysis.py using Python's built-in unittest
(zero external dependencies, so it runs anywhere -- CI, HackerRank-style
graders, or a plain `python3 -m unittest`).

Run with:
    python3 -m unittest test_order_analysis.py -v
"""

import json
import os
import tempfile
import unittest

import order_analysis as oa


SAMPLE = [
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


class TestValidation(unittest.TestCase):
    def test_valid_orders_pass_through(self):
        cleaned = oa.validate_orders(SAMPLE)
        self.assertEqual(len(cleaned), len(SAMPLE))

    def test_strips_whitespace(self):
        cleaned = oa.validate_orders([("  Alice  ", " Laptop ", 800, " Electronics ")])
        self.assertEqual(cleaned[0], ("Alice", "Laptop", 800.0, "Electronics"))

    def test_coerces_string_price_to_float(self):
        cleaned = oa.validate_orders([("Alice", "Laptop", "800", "Electronics")])
        self.assertEqual(cleaned[0][2], 800.0)

    def test_wrong_field_count_raises(self):
        with self.assertRaises(ValueError):
            oa.validate_orders([("Alice", "Laptop", 800)])

    def test_empty_customer_raises(self):
        with self.assertRaises(ValueError):
            oa.validate_orders([("", "Laptop", 800, "Electronics")])

    def test_whitespace_only_customer_raises(self):
        with self.assertRaises(ValueError):
            oa.validate_orders([("   ", "Laptop", 800, "Electronics")])

    def test_non_numeric_price_raises(self):
        with self.assertRaises(ValueError):
            oa.validate_orders([("Alice", "Laptop", "free", "Electronics")])

    def test_negative_price_raises(self):
        with self.assertRaises(ValueError):
            oa.validate_orders([("Alice", "Laptop", -5, "Electronics")])

    def test_zero_price_is_allowed(self):
        cleaned = oa.validate_orders([("Alice", "Freebie", 0, "Electronics")])
        self.assertEqual(cleaned[0][2], 0.0)

    def test_empty_order_list_is_valid(self):
        self.assertEqual(oa.validate_orders([]), [])


class TestTask1Storage(unittest.TestCase):
    def test_customer_list_unique_and_ordered(self):
        self.assertEqual(
            oa.get_customer_list(SAMPLE),
            ["Alice", "Bob", "Charlie", "Diana", "Ethan", "Fiona"],
        )

    def test_customer_list_empty_input(self):
        self.assertEqual(oa.get_customer_list([]), [])

    def test_customer_orders_map(self):
        result = oa.build_customer_orders_map(SAMPLE)
        self.assertEqual(result["Alice"], ["Laptop", "Headphones", "Jacket"])
        self.assertEqual(result["Charlie"], ["Blender"])

    def test_customer_orders_map_missing_customer_returns_keyerror_semantics(self):
        result = oa.build_customer_orders_map(SAMPLE)
        self.assertNotIn("Zoe", result)  # customer with no orders isn't fabricated


class TestTask2Categories(unittest.TestCase):
    def test_product_category_map(self):
        mapping = oa.build_product_category_map(SAMPLE)
        self.assertEqual(mapping["Laptop"], "Electronics")
        self.assertEqual(mapping["Mixer"], "Home Essentials")

    def test_last_occurrence_wins_for_duplicate_product_names(self):
        dirty = [("A", "Widget", 10, "Electronics"), ("B", "Widget", 20, "Clothing")]
        mapping = oa.build_product_category_map(dirty)
        self.assertEqual(mapping["Widget"], "Clothing")

    def test_unique_categories(self):
        self.assertEqual(
            oa.get_unique_categories(SAMPLE),
            {"Electronics", "Clothing", "Home Essentials"},
        )

    def test_unique_categories_empty(self):
        self.assertEqual(oa.get_unique_categories([]), set())


class TestTask3SpendingClassification(unittest.TestCase):
    def test_spending_totals(self):
        spending = oa.calculate_customer_spending(SAMPLE)
        self.assertEqual(spending["Alice"], 940)
        self.assertEqual(spending["Bob"], 60)
        self.assertEqual(spending["Fiona"], 45)

    def test_classify_high_value(self):
        self.assertEqual(oa.classify_customer(100.01), "High-value buyer")
        self.assertEqual(oa.classify_customer(940), "High-value buyer")

    def test_classify_moderate_boundaries_inclusive(self):
        # spec: "between $50 and $100" -> both ends count as moderate
        self.assertEqual(oa.classify_customer(50), "Moderate buyer")
        self.assertEqual(oa.classify_customer(100), "Moderate buyer")
        self.assertEqual(oa.classify_customer(75), "Moderate buyer")

    def test_classify_low_value(self):
        self.assertEqual(oa.classify_customer(49.99), "Low-value buyer")
        self.assertEqual(oa.classify_customer(0), "Low-value buyer")

    def test_classify_custom_thresholds(self):
        # Same function reused with a different business rule
        self.assertEqual(oa.classify_customer(150, high_threshold=200, moderate_threshold=100), "Moderate buyer")
        self.assertEqual(oa.classify_customer(50, high_threshold=200, moderate_threshold=100), "Low-value buyer")
        self.assertEqual(oa.classify_customer(150, high_threshold=100, moderate_threshold=50), "High-value buyer")

    def test_classify_all_customers_matches_expected_tiers(self):
        spending = oa.calculate_customer_spending(SAMPLE)
        tiers = oa.classify_all_customers(spending)
        self.assertEqual(tiers["Alice"], "High-value buyer")
        self.assertEqual(tiers["Bob"], "Moderate buyer")
        self.assertEqual(tiers["Charlie"], "Moderate buyer")
        self.assertEqual(tiers["Diana"], "High-value buyer")
        self.assertEqual(tiers["Ethan"], "High-value buyer")
        self.assertEqual(tiers["Fiona"], "Low-value buyer")


class TestTask4Insights(unittest.TestCase):
    def test_category_revenue(self):
        revenue = oa.calculate_category_revenue(SAMPLE)
        self.assertEqual(revenue["Electronics"], 1350)
        self.assertEqual(revenue["Clothing"], 260)
        self.assertEqual(revenue["Home Essentials"], 150)

    def test_unique_products_count(self):
        self.assertEqual(len(oa.get_unique_products(SAMPLE)), 8)

    def test_customers_by_category(self):
        self.assertEqual(oa.get_customers_by_category(SAMPLE, "Electronics"), ["Alice", "Ethan"])

    def test_customers_by_category_no_matches(self):
        self.assertEqual(oa.get_customers_by_category(SAMPLE, "Toys"), [])

    def test_top_n_customers(self):
        spending = oa.calculate_customer_spending(SAMPLE)
        top3 = oa.get_top_n_customers(spending, 3)
        self.assertEqual([c for c, _ in top3], ["Alice", "Ethan", "Diana"])

    def test_top_n_zero_returns_empty(self):
        spending = oa.calculate_customer_spending(SAMPLE)
        self.assertEqual(oa.get_top_n_customers(spending, 0), [])

    def test_top_n_negative_raises(self):
        with self.assertRaises(ValueError):
            oa.get_top_n_customers({"A": 10}, -1)

    def test_top_n_ties_broken_alphabetically(self):
        spending = {"Zack": 100, "Amy": 100, "Bob": 100}
        top = oa.get_top_n_customers(spending, 3)
        self.assertEqual([c for c, _ in top], ["Amy", "Bob", "Zack"])

    def test_top_n_larger_than_population(self):
        spending = {"Amy": 10, "Bob": 20}
        self.assertEqual(len(oa.get_top_n_customers(spending, 50)), 2)


class TestTask5SetOperations(unittest.TestCase):
    def test_customer_categories(self):
        cats = oa.get_customer_categories(SAMPLE)
        self.assertEqual(cats["Alice"], {"Electronics", "Clothing"})
        self.assertEqual(cats["Charlie"], {"Home Essentials"})

    def test_multi_category_customers(self):
        self.assertEqual(oa.get_multi_category_customers(SAMPLE), {"Alice", "Diana", "Ethan"})

    def test_single_category_customers_excluded(self):
        multi = oa.get_multi_category_customers(SAMPLE)
        self.assertNotIn("Bob", multi)
        self.assertNotIn("Charlie", multi)
        self.assertNotIn("Fiona", multi)

    def test_customers_in_both_categories(self):
        self.assertEqual(
            oa.get_customers_in_both_categories(SAMPLE, "Electronics", "Clothing"),
            {"Alice", "Ethan"},
        )

    def test_customers_in_both_categories_no_overlap(self):
        self.assertEqual(
            oa.get_customers_in_both_categories(SAMPLE, "Electronics", "Home Essentials"),
            set(),
        )

    def test_customers_in_both_categories_unknown_category(self):
        self.assertEqual(oa.get_customers_in_both_categories(SAMPLE, "Electronics", "Toys"), set())


class TestBuildSummary(unittest.TestCase):
    def test_summary_has_all_expected_keys(self):
        summary = oa.build_summary(SAMPLE)
        expected_keys = {
            "customers", "customer_orders", "product_category", "categories",
            "spending", "classification", "category_revenue", "unique_products",
            "customer_categories", "multi_category_customers", "top_customers",
        }
        self.assertEqual(set(summary.keys()), expected_keys)

    def test_summary_on_empty_dataset(self):
        summary = oa.build_summary([])
        self.assertEqual(summary["customers"], [])
        self.assertEqual(summary["spending"], {})
        self.assertEqual(summary["categories"], set())
        self.assertEqual(summary["top_customers"], [])

    def test_summary_single_order(self):
        summary = oa.build_summary([("Solo", "Widget", 30, "Misc")])
        self.assertEqual(summary["classification"]["Solo"], "Low-value buyer")
        self.assertNotIn("Solo", summary["multi_category_customers"])

    def test_summary_rejects_invalid_orders(self):
        with self.assertRaises(ValueError):
            oa.build_summary([("Bad", "Widget", -5, "Misc")])

    def test_summary_respects_custom_thresholds(self):
        summary = oa.build_summary(SAMPLE, high_threshold=1000, moderate_threshold=500)
        # Nobody exceeds 1000, so nobody is "High-value" under this rule
        self.assertNotIn("High-value buyer", summary["classification"].values())


class TestFileLoaders(unittest.TestCase):
    def test_load_orders_from_csv(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as f:
            f.write("customer,product,price,category\n")
            f.write("Alice,Laptop,800,Electronics\n")
            f.write("Bob,Jeans,40,Clothing\n")
            path = f.name
        try:
            orders = oa.load_orders_from_csv(path)
            self.assertEqual(len(orders), 2)
            self.assertEqual(orders[0], ("Alice", "Laptop", 800.0, "Electronics"))
        finally:
            os.remove(path)

    def test_load_orders_from_csv_missing_columns_raises(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as f:
            f.write("name,item,cost\n")
            f.write("Alice,Laptop,800\n")
            path = f.name
        try:
            with self.assertRaises(ValueError):
                oa.load_orders_from_csv(path)
        finally:
            os.remove(path)

    def test_load_orders_from_json_object_form(self):
        data = [{"customer": "Alice", "product": "Laptop", "price": 800, "category": "Electronics"}]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(data, f)
            path = f.name
        try:
            orders = oa.load_orders_from_json(path)
            self.assertEqual(orders, [("Alice", "Laptop", 800.0, "Electronics")])
        finally:
            os.remove(path)

    def test_load_orders_from_json_array_form(self):
        data = [["Alice", "Laptop", 800, "Electronics"]]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(data, f)
            path = f.name
        try:
            orders = oa.load_orders_from_json(path)
            self.assertEqual(orders, [("Alice", "Laptop", 800.0, "Electronics")])
        finally:
            os.remove(path)


class TestScalesToADifferentDataset(unittest.TestCase):
    """Proves the library is NOT hardcoded to the sample -- a completely
    different dataset (different names, categories, price scale) produces
    correct, self-consistent results."""

    def test_alternate_dataset(self):
        orders = [
            ("Priya", "Desk", 4500, "Furniture"),
            ("Priya", "Lamp", 800, "Furniture"),
            ("Raj", "Notebook", 60, "Stationery"),
            ("Raj", "Pen", 20, "Stationery"),
            ("Raj", "Desk", 4500, "Furniture"),
            ("Sam", "Pen", 20, "Stationery"),
        ]
        summary = oa.build_summary(orders, high_threshold=2000, moderate_threshold=100)
        self.assertEqual(summary["categories"], {"Furniture", "Stationery"})
        self.assertEqual(summary["spending"]["Raj"], 4580)
        self.assertEqual(summary["classification"]["Raj"], "High-value buyer")
        self.assertEqual(summary["classification"]["Sam"], "Low-value buyer")
        self.assertEqual(summary["multi_category_customers"], {"Raj"})
        self.assertEqual(
            oa.get_customers_in_both_categories(orders, "Furniture", "Stationery"),
            {"Raj"},
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
