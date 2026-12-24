from pathlib import Path
import numpy as np
import pandas as pd

from src.config import SAMPLE_SUPERSTORE_PATH


def generate_sample_superstore(
    output_path: Path | str = SAMPLE_SUPERSTORE_PATH, n_orders: int = 260, seed: int = 42
) -> Path:
    """Generate a synthetic Superstore-style dataset at order-line grain."""
    rng = np.random.default_rng(seed)

    segments = ["Consumer", "Corporate", "Home Office"]
    regions = {
        "West": ["California", "Washington", "Oregon", "Arizona"],
        "East": ["New York", "Pennsylvania", "Ohio", "Massachusetts"],
        "Central": ["Texas", "Illinois", "Michigan", "Minnesota"],
        "South": ["Florida", "Georgia", "North Carolina", "Virginia"],
    }
    ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]
    catalog = {
        "Technology": [
            ("Phones", "SmartPhone X1", 650),
            ("Accessories", "Wireless Keyboard", 85),
            ("Machines", "Laser Printer Pro", 420),
            ("Copiers", "Office Copier 300", 1200),
        ],
        "Furniture": [
            ("Chairs", "Ergonomic Desk Chair", 280),
            ("Tables", "Conference Table", 720),
            ("Bookcases", "Oak Bookcase", 210),
            ("Furnishings", "LED Desk Lamp", 45),
        ],
        "Office Supplies": [
            ("Binders", "Heavy Duty Binder", 22),
            ("Paper", "Copy Paper Box", 38),
            ("Storage", "Archive Storage Bin", 55),
            ("Art", "Marker Set", 18),
        ],
    }

    customers = [f"CUST-{i:03d}" for i in range(1, 75)]
    base_date = pd.Timestamp("2024-01-01")
    rows = []

    for order_idx in range(1, n_orders + 1):
        order_id = f"ORD-{order_idx:05d}"
        order_date = base_date + pd.Timedelta(days=int(rng.integers(0, 730)))  # 2 years
        ship_mode = str(rng.choice(ship_modes, p=[0.55, 0.20, 0.17, 0.08]))
        ship_days = {
            "Same Day": 0,
            "First Class": int(rng.integers(1, 3)),
            "Second Class": int(rng.integers(2, 5)),
            "Standard Class": int(rng.integers(4, 8)),
        }[ship_mode]
        ship_date = order_date + pd.Timedelta(days=ship_days)

        customer_id = str(rng.choice(customers))
        segment = str(rng.choice(segments, p=[0.52, 0.30, 0.18]))
        region = str(rng.choice(list(regions.keys()), p=[0.32, 0.28, 0.23, 0.17]))
        state = str(rng.choice(regions[region]))

        # Multi-line orders (1 to 3 items per order) to test distinct order counting
        n_lines = int(rng.choice([1, 2, 3], p=[0.55, 0.30, 0.15]))
        for _ in range(n_lines):
            cat = str(rng.choice(list(catalog.keys()), p=[0.28, 0.24, 0.48]))
            sub_cat, prod_name, base_price = catalog[cat][int(rng.integers(0, len(catalog[cat])))]
            qty = int(rng.integers(1, 7))
            discount = float(rng.choice([0.0, 0.1, 0.2, 0.3, 0.4, 0.5], p=[0.48, 0.14, 0.18, 0.08, 0.07, 0.05]))
            unit_price = base_price * float(rng.uniform(0.9, 1.12))
            sales = round(unit_price * qty * (1 - discount), 2)

            # High discounts can produce realistic negative profit
            base_margin = {"Technology": 0.24, "Furniture": 0.16, "Office Supplies": 0.28}[cat]
            eff_margin = base_margin - (discount * 0.78) + float(rng.normal(0, 0.04))
            profit = round(sales * eff_margin, 2)

            rows.append(
                {
                    "Order ID": order_id,
                    "Order Date": order_date.strftime("%Y-%m-%d"),
                    "Ship Date": ship_date.strftime("%Y-%m-%d"),
                    "Ship Mode": ship_mode,
                    "Customer ID": customer_id,
                    "Segment": segment,
                    "Region": region,
                    "State": state,
                    "Category": cat,
                    "Sub-Category": sub_cat,
                    "Product Name": prod_name,
                    "Sales": sales,
                    "Quantity": qty,
                    "Discount": discount,
                    "Profit": profit,
                }
            )

    df = pd.DataFrame(rows)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def load_csv(source) -> pd.DataFrame:
    df = pd.read_csv(source)
    df.columns = [str(c).strip() for c in df.columns]
    for dcol in ["Order Date", "Ship Date"]:
        if dcol in df.columns:
            df[dcol] = pd.to_datetime(df[dcol], errors="coerce")
    if "Order Date" in df.columns and "Ship Date" in df.columns:
        df["Shipping Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    if "Order Date" in df.columns:
        df["Year"] = df["Order Date"].dt.year
        df["Month Number"] = df["Order Date"].dt.month
        df["Year-Month"] = df["Order Date"].dt.to_period("M").astype(str)
    return df