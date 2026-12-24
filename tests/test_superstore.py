import pandas as pd

from src.data_loader import generate_sample_superstore, load_csv
from src.model_measures import compute_dax_kpis, compute_group_performance


def test_dax_kpis_distinct_orders_and_aov():
    df = pd.DataFrame(
        {
            "Order ID": ["ORD-1", "ORD-1", "ORD-2"],  # 2 distinct orders
            "Sales": [100.0, 200.0, 300.0],            # Total Sales = 600
            "Profit": [20.0, -50.0, 90.0],             # Total Profit = 60 (10% margin)
            "Quantity": [1, 2, 3],
            "Shipping Days": [2, 2, 4],
            "Region": ["West", "West", "East"],
        }
    )
    kpis = compute_dax_kpis(df)
    assert kpis["total_orders"] == 2
    assert kpis["total_sales"] == 600.0
    assert kpis["total_profit"] == 60.0
    assert kpis["profit_margin_pct"] == 10.0
    assert kpis["aov"] == 300.0


def test_sample_generation_and_grouping(tmp_path):
    csv_path = generate_sample_superstore(tmp_path / "ss.csv", n_orders=40, seed=42)
    df = load_csv(csv_path)
    reg = compute_group_performance(df, "Region")
    assert not reg.empty
    assert "Sales" in reg.columns