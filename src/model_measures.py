import pandas as pd


def compute_dax_kpis(df: pd.DataFrame) -> dict:
    """Compute Power BI / DAX-equivalent KPI measures at order-line grain."""
    if df.empty:
        return {
            "total_sales": 0.0,
            "total_profit": 0.0,
            "total_quantity": 0,
            "total_orders": 0,
            "profit_margin_pct": 0.0,
            "aov": 0.0,
            "avg_ship_days": 0.0,
        }

    total_sales = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())
    total_quantity = int(df["Quantity"].sum())
    total_orders = int(df["Order ID"].nunique()) if "Order ID" in df.columns else len(df)
    profit_margin_pct = (total_profit / total_sales * 100) if total_sales != 0 else 0.0
    aov = (total_sales / total_orders) if total_orders > 0 else 0.0
    avg_ship_days = (
        float(df["Shipping Days"].dropna().mean()) if "Shipping Days" in df.columns and not df["Shipping Days"].dropna().empty else 0.0
    )

    return {
        "total_sales": round(total_sales, 2),
        "total_profit": round(total_profit, 2),
        "total_quantity": total_quantity,
        "total_orders": total_orders,
        "profit_margin_pct": round(profit_margin_pct, 2),
        "aov": round(aov, 2),
        "avg_ship_days": round(avg_ship_days, 2),
    }


def compute_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "Year-Month" not in df.columns:
        return pd.DataFrame()
    trend = (
        df.groupby("Year-Month", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
        .sort_values("Year-Month")
    )
    return trend


def compute_group_performance(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    if df.empty or group_col not in df.columns:
        return pd.DataFrame()
    grp = df.groupby(group_col, as_index=False).agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum"),
        Orders=("Order ID", "nunique"),
    )
    grp["Profit Margin %"] = (grp["Profit"] / grp["Sales"].replace(0, pd.NA) * 100).round(2)
    return grp.sort_values("Sales", ascending=False).reset_index(drop=True)