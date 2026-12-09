

# ---------------------------------------------------------------------------
# TASK 1: Store customer orders
# ---------------------------------------------------------------------------

# List of customer names
customers = ["Alice", "Bob", "Charlie", "Diana", "Ethan", "Fiona"]

# Each order stored as a tuple: (customer_name, product, price, category)
orders = [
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

# Dictionary: customer name -> list of products ordered
customer_orders = {}
for cust, product, price, category in orders:
    customer_orders.setdefault(cust, []).append(product)

print("=" * 70)
print("TASK 1: Customer Orders Storage")
print("=" * 70)
print(f"Customer list: {customers}\n")
print("Customer -> Products ordered:")
for cust, products in customer_orders.items():
    print(f"  {cust}: {products}")

# ---------------------------------------------------------------------------
# TASK 2: Classify products by category
# ---------------------------------------------------------------------------

# Dictionary mapping each product to its category
product_category = {product: category for _, product, _, category in orders}

# Set of unique product categories
categories = set(product_category.values())

print("\n" + "=" * 70)
print("TASK 2: Product Category Classification")
print("=" * 70)
print("Product -> Category map:")
for product, category in product_category.items():
    print(f"  {product}: {category}")
print(f"\nAvailable product categories: {categories}")

# ---------------------------------------------------------------------------
# TASK 3: Analyze customer orders (spending totals & classification)
# ---------------------------------------------------------------------------

# Total amount spent per customer
customer_spending = {}
for cust, product, price, category in orders:
    customer_spending[cust] = customer_spending.get(cust, 0) + price

# Classify each customer by spending tier
customer_classification = {}
for cust, total in customer_spending.items():
    if total > 100:
        tier = "High-value buyer"
    elif 50 <= total <= 100:
        tier = "Moderate buyer"
    else:
        tier = "Low-value buyer"
    customer_classification[cust] = tier

print("\n" + "=" * 70)
print("TASK 3: Customer Spending Analysis")
print("=" * 70)
for cust in customers:
    print(f"  {cust}: ${customer_spending.get(cust, 0):>4} -> {customer_classification.get(cust, 'No purchases')}")

# ---------------------------------------------------------------------------
# TASK 4: Generate business insights
# ---------------------------------------------------------------------------

# Total revenue per product category
category_revenue = {}
for cust, product, price, category in orders:
    category_revenue[category] = category_revenue.get(category, 0) + price

# Unique products across all orders (set)
unique_products = {product for _, product, _, _ in orders}

# List comprehension: customers who purchased Electronics (no duplicates, order preserved)
electronics_buyers = list(dict.fromkeys(
    cust for cust, product, price, category in orders if category == "Electronics"
))

# Top 3 highest-spending customers (sorted)
top_3_customers = sorted(customer_spending.items(), key=lambda x: x[1], reverse=True)[:3]

print("\n" + "=" * 70)
print("TASK 4: Business Insights")
print("=" * 70)
print("Total revenue per category:")
for category, revenue in category_revenue.items():
    print(f"  {category}: ${revenue}")

print(f"\nUnique products sold ({len(unique_products)}): {unique_products}")

print(f"\nCustomers who purchased Electronics: {electronics_buyers}")

print("\nTop 3 highest-spending customers:")
for rank, (cust, total) in enumerate(top_3_customers, start=1):
    print(f"  {rank}. {cust} - ${total}")

# ---------------------------------------------------------------------------
# TASK 5: Organize and display data (set operations)
# ---------------------------------------------------------------------------

# Build a set of categories purchased from, per customer
customer_categories = {}
for cust, product, price, category in orders:
    customer_categories.setdefault(cust, set()).add(category)

# Customers who purchased from more than one category
multi_category_customers = {cust for cust, cats in customer_categories.items() if len(cats) > 1}

# Customers who bought both Electronics AND Clothing (set intersection)
electronics_set = {cust for cust, product, price, category in orders if category == "Electronics"}
clothing_set = {cust for cust, product, price, category in orders if category == "Clothing"}
electronics_and_clothing = electronics_set & clothing_set

print("\n" + "=" * 70)
print("TASK 5: Customer Summary & Set Operations")
print("=" * 70)
print("Customer summary:")
for cust in customers:
    total = customer_spending.get(cust, 0)
    tier = customer_classification.get(cust, "No purchases")
    print(f"  {cust}: Total spent = ${total}, Classification = {tier}")

print(f"\nCustomers who purchased from multiple categories: {multi_category_customers}")
print(f"Customers who bought both Electronics and Clothing: {electronics_and_clothing}")

print("\n" + "=" * 70)
print("END OF ANALYSIS")
print("=" * 70)
