import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from src.config import DEFAULT_SEED, SAMPLE_SUPERSTORE_PATH
from src.data_loader import generate_sample_superstore, load_csv
from src.exporter import df_to_csv_bytes
from src.model_measures import (
    compute_dax_kpis,
    compute_group_performance,
    compute_monthly_trend,
)

st.set_page_config(
    page_title="Superstore Sales Dashboard | BI & DAX Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Midnight Indigo + Electric Cyan & Emerald BI Theme
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at 82% 10%, rgba(6, 182, 212, 0.14), transparent 34%),
                    radial-gradient(circle at 12% 88%, rgba(16, 185, 129, 0.12), transparent 34%),
                    linear-gradient(145deg, #070B16 0%, #0D1426 52%, #080E1C 100%);
        color: #F8FAFC;
        font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #060913 0%, #0C1324 100%);
        border-right: 1px solid rgba(6, 182, 212, 0.22);
    }
    section[data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    .sidebar-brand {
        background: linear-gradient(135deg, rgba(6, 182, 212, 0.16), rgba(16, 185, 129, 0.12));
        border: 1px solid rgba(6, 182, 212, 0.38);
        border-radius: 14px;
        padding: 1rem 1.1rem;
        margin-bottom: 1.1rem;
    }
    .sidebar-brand-title {
        font-size: 1.28rem;
        font-weight: 800;
        background: linear-gradient(90deg, #22D3EE 0%, #34D399 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .sidebar-pill {
        display: inline-block;
        margin-top: 0.35rem;
        padding: 0.16rem 0.58rem;
        border-radius: 999px;
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        color: #67E8F9 !important;
        background: rgba(6, 182, 212, 0.16);
        border: 1px solid rgba(6, 182, 212, 0.4);
    }
    .nav-label {
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        color: #94A3B8 !important;
        margin: 0.5rem 0 0.45rem 0.2rem;
        text-transform: uppercase;
    }
    section[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        text-align: left !important;
        justify-content: flex-start !important;
        background: rgba(15, 23, 42, 0.72) !important;
        color: #E2E8F0 !important;
        border: 1px solid rgba(148, 163, 184, 0.18) !important;
        border-radius: 11px !important;
        padding: 0.62rem 0.95rem !important;
        font-weight: 600 !important;
        margin-bottom: 0.3rem !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"] {
        background: linear-gradient(90deg, rgba(6, 182, 212, 0.28) 0%, rgba(16, 185, 129, 0.20) 100%) !important;
        border: 1px solid #22D3EE !important;
        color: #ECFEFF !important;
        box-shadow: 0 0 16px rgba(34, 211, 238, 0.26) !important;
    }
    .hero-card {
        background: linear-gradient(125deg, rgba(15, 23, 42, 0.92) 0%, rgba(19, 34, 58, 0.78) 100%);
        border: 1px solid rgba(6, 182, 212, 0.36);
        border-left: 5px solid #06B6D4;
        border-radius: 16px;
        padding: 1.4rem 1.8rem;
        margin-bottom: 1.2rem;
    }
    div[data-testid="stMetric"] {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-top: 3px solid #06B6D4;
        border-radius: 12px;
        padding: 0.95rem 1.15rem;
    }
    div[data-testid="stMetricLabel"] { color: #94A3B8 !important; font-weight: 600 !important; }
    div[data-testid="stMetricValue"] { color: #F8FAFC !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

plt.rcParams.update(
    {
        "figure.facecolor": "#0D1426",
        "axes.facecolor": "#0D1426",
        "axes.edgecolor": "#334155",
        "axes.labelcolor": "#E2E8F0",
        "xtick.color": "#94A3B8",
        "ytick.color": "#94A3B8",
        "text.color": "#F8FAFC",
        "grid.color": "#1E293B",
    }
)


def apply_slicers(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
    out = df.copy()
    st.sidebar.markdown("---")
    st.sidebar.markdown('<div class="nav-label">Global Slicers</div>', unsafe_allow_html=True)

    if "Year" in out.columns:
        years = sorted(out["Year"].dropna().astype(int).unique().tolist())
        sel_years = st.sidebar.multiselect("Year", years, default=years)
        out = out[out["Year"].isin(sel_years)]

    if "Region" in out.columns:
        regions = sorted(out["Region"].dropna().astype(str).unique().tolist())
        sel_regions = st.sidebar.multiselect("Region", regions, default=regions)
        out = out[out["Region"].astype(str).isin(sel_regions)]

    if "Category" in out.columns:
        cats = sorted(out["Category"].dropna().astype(str).unique().tolist())
        sel_cats = st.sidebar.multiselect("Category", cats, default=cats)
        out = out[out["Category"].astype(str).isin(sel_cats)]

    return out


def main() -> None:
    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <p class="sidebar-brand-title">🛒 Superstore BI</p>
            <div class="sidebar-pill">• STAR SCHEMA & DAX MEASURES</div>
            <div style="font-size:0.76rem;color:#A7F3D0;margin-top:0.3rem;">
                Order-Line Grain • Distinct Orders
            </div>
        </div>
        <div class="nav-label">Report Pages</div>
        """,
        unsafe_allow_html=True,
    )

    nav_items = [
        ("📊  Executive Overview", "Executive Overview"),
        ("📦  Product Performance", "Product Performance"),
        ("🗺️  Regional Analysis", "Regional Analysis"),
        ("👥  Customer Insights", "Customer Insights"),
        ("🚚  Order & Shipping", "Order & Shipping"),
    ]

    if "ss_page" not in st.session_state:
        st.session_state["ss_page"] = "Executive Overview"

    for label, target in nav_items:
        is_active = st.session_state["ss_page"] == target
        if st.sidebar.button(
            label,
            key=f"ss_nav_{target}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state["ss_page"] = target
            st.rerun()

    page = st.session_state["ss_page"]
    raw_df = st.session_state.get("ss_df")
    df = apply_slicers(raw_df) if raw_df is not None else None

    # --- Executive Overview ---
    if page == "Executive Overview":
        st.markdown(
            """
            <div class="hero-card">
                <h1 style="margin:0;color:#F8FAFC;">Superstore Sales Dashboard</h1>
                <p style="color:#CBD5E1;margin:0.35rem 0 0;">
                    Interactive retail BI dashboard replicating Power BI Star-Schema & DAX KPIs:
                    distinct Order IDs, profit margin, AOV, loss-making products, and shipping analysis.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_up, col_gen = st.columns([2, 1])
        with col_up:
            uploaded = st.file_uploader("Upload Superstore CSV (order-line grain)", type=["csv"])
        with col_gen:
            st.write("")
            if st.button("Load Synthetic Superstore Data", use_container_width=True):
                path = generate_sample_superstore(SAMPLE_SUPERSTORE_PATH, n_orders=260, seed=DEFAULT_SEED)
                st.session_state["ss_df"] = load_csv(path)
                st.success("Loaded synthetic Superstore sample dataset.")
                st.rerun()

        if uploaded is not None:
            try:
                st.session_state["ss_df"] = load_csv(uploaded)
                st.success("CSV uploaded successfully.")
                st.rerun()
            except Exception as exc:
                st.error(f"Could not read CSV: {exc}")

        if df is not None and not df.empty:
            kpis = compute_dax_kpis(df)
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Total Sales", f"${kpis['total_sales']:,.0f}")
            c2.metric("Total Profit", f"${kpis['total_profit']:,.0f}")
            c3.metric("Profit Margin", f"{kpis['profit_margin_pct']:.1f}%")
            c4.metric("Distinct Orders", f"{kpis['total_orders']:,}")
            c5.metric("Avg Order Value", f"${kpis['aov']:,.0f}")

            m1, m2 = st.columns([1.4, 1])
            with m1:
                st.subheader("Monthly Sales & Profit Trend")
                trend = compute_monthly_trend(df)
                if not trend.empty:
                    fig, ax = plt.subplots(figsize=(7, 3.6))
                    ax.plot(trend["Year-Month"], trend["Sales"], color="#06B6D4", marker="o", label="Sales")
                    ax.plot(trend["Year-Month"], trend["Profit"], color="#10B981", marker="o", label="Profit")
                    ax.axhline(0, color="#F43F5E", linestyle="--", linewidth=0.9)
                    plt.xticks(rotation=45, ha="right", fontsize=8)
                    ax.legend(facecolor="#0D1426", edgecolor="#334155")
                    ax.grid(alpha=0.3)
                    st.pyplot(fig)

            with m2:
                st.subheader("Sales by Region")
                reg_df = compute_group_performance(df, "Region")
                fig2, ax2 = plt.subplots(figsize=(5.5, 3.6))
                sns.barplot(data=reg_df, x="Sales", y="Region", color="#06B6D4", ax=ax2)
                ax2.set_ylabel("")
                st.pyplot(fig2)

            b1, b2 = st.columns(2)
            with b1:
                st.subheader("Profit by Category (Negative Visible)")
                cat_df = compute_group_performance(df, "Category")
                colors = ["#10B981" if v >= 0 else "#F43F5E" for v in cat_df["Profit"]]
                fig3, ax3 = plt.subplots(figsize=(5.5, 3.2))
                ax3.bar(cat_df["Category"], cat_df["Profit"], color=colors)
                ax3.axhline(0, color="#94A3B8", linewidth=0.8)
                ax3.set_ylabel("Profit ($)")
                st.pyplot(fig3)
            with b2:
                st.subheader("Sales by Segment")
                seg_df = compute_group_performance(df, "Segment")
                fig4, ax4 = plt.subplots(figsize=(5.5, 3.2))
                ax4.pie(
                    seg_df["Sales"],
                    labels=seg_df["Segment"],
                    autopct="%1.1f%%",
                    colors=["#06B6D4", "#10B981", "#F59E0B"],
                    wedgeprops=dict(width=0.45, edgecolor="#0D1426", linewidth=2),
                    textprops={"color": "#F8FAFC"},
                )
                st.pyplot(fig4)

            st.download_button(
                "Export Filtered Superstore CSV",
                data=df_to_csv_bytes(df),
                file_name="superstore_filtered_export.csv",
                mime="text/csv",
            )

    # --- Product Performance ---
    elif page == "Product Performance":
        st.title("Product Performance & Discount Impact")
        if df is None or df.empty:
            st.info("Load a dataset on **Executive Overview** first.")
            return

        sub_df = compute_group_performance(df, "Sub-Category")
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Profit by Sub-Category")
            fig, ax = plt.subplots(figsize=(6, 4.2))
            colors = ["#10B981" if v >= 0 else "#F43F5E" for v in sub_df.sort_values("Profit")["Profit"]]
            sorted_sub = sub_df.sort_values("Profit")
            ax.barh(sorted_sub["Sub-Category"], sorted_sub["Profit"], color=colors)
            ax.axvline(0, color="#94A3B8", linewidth=0.9)
            ax.set_xlabel("Profit ($)")
            st.pyplot(fig)

        with c2:
            st.subheader("Discount vs Profit (Correlation ≠ Causation)")
            fig2, ax2 = plt.subplots(figsize=(6, 4.2))
            sns.scatterplot(
                data=df,
                x="Discount",
                y="Profit",
                hue="Category",
                palette=["#06B6D4", "#F59E0B", "#10B981"],
                alpha=0.75,
                ax=ax2,
            )
            ax2.axhline(0, color="#F43F5E", linestyle="--", linewidth=0.9)
            st.pyplot(fig2)

        st.subheader("Sub-Category Performance Matrix")
        st.dataframe(sub_df, use_container_width=True)

    # --- Regional Analysis ---
    elif page == "Regional Analysis":
        st.title("Regional & State Performance")
        if df is None or df.empty:
            st.info("Load a dataset on **Executive Overview** first.")
            return

        reg_df = compute_group_performance(df, "Region")
        state_df = compute_group_performance(df, "State")

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Regional Summary")
            st.dataframe(reg_df, use_container_width=True)
        with c2:
            st.subheader("Top 10 States by Sales")
            fig, ax = plt.subplots(figsize=(6, 3.8))
            sns.barplot(data=state_df.head(10), x="Sales", y="State", color="#10B981", ax=ax)
            ax.set_ylabel("")
            st.pyplot(fig)

    # --- Customer Insights ---
    elif page == "Customer Insights":
        st.title("Customer Segment Insights")
        if df is None or df.empty:
            st.info("Load a dataset on **Executive Overview** first.")
            return

        seg_df = compute_group_performance(df, "Segment")
        cust_df = compute_group_performance(df, "Customer ID").head(12)

        c1, c2 = st.columns([1, 1.3])
        with c1:
            st.subheader("Segment Matrix")
            st.dataframe(seg_df, use_container_width=True)
        with c2:
            st.subheader("Top 12 Customers by Sales")
            fig, ax = plt.subplots(figsize=(6.2, 3.8))
            sns.barplot(data=cust_df, x="Sales", y="Customer ID", color="#06B6D4", ax=ax)
            ax.set_ylabel("")
            st.pyplot(fig)

    # --- Order & Shipping ---
    elif page == "Order & Shipping":
        st.title("Order Volume & Shipping Mode Analysis")
        if df is None or df.empty:
            st.info("Load a dataset on **Executive Overview** first.")
            return

        kpis = compute_dax_kpis(df)
        st.metric("Average Shipping Duration", f"{kpis['avg_ship_days']} days")

        ship_df = compute_group_performance(df, "Ship Mode")
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Distinct Orders by Ship Mode")
            fig, ax = plt.subplots(figsize=(6, 3.6))
            sns.barplot(data=ship_df, x="Ship Mode", y="Orders", color="#06B6D4", ax=ax)
            plt.xticks(rotation=15)
            st.pyplot(fig)
        with c2:
            if "Shipping Days" in df.columns:
                st.subheader("Shipping Days Distribution")
                fig2, ax2 = plt.subplots(figsize=(6, 3.6))
                sns.boxplot(data=df, x="Ship Mode", y="Shipping Days", color="#10B981", ax=ax2)
                plt.xticks(rotation=15)
                st.pyplot(fig2)


if __name__ == "__main__":
    main()