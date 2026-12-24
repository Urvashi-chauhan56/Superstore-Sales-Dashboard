# Superstore Sales Dashboard 🛒📊

An interactive retail Business Intelligence (BI) dashboard built with **Python, Pandas, NumPy, Matplotlib, Seaborn, and Streamlit**, replicating Power BI **Star-Schema** modelling and **DAX-equivalent KPI measures** at order-line grain.

## Features
- **Custom Branded Navigation:** Glassmorphic cyan-and-emerald sidebar with active glowing navigation pills and global slicers (**Year**, **Region**, **Category**).
- **DAX-Equivalent KPI Measures:**
  - `Total Sales`, `Total Profit`, `Total Quantity`
  - `Total Orders` (distinct `Order ID` count — never double-counting multi-line orders)
  - `Profit Margin %` (`Total Profit / Total Sales`)
  - `Average Order Value (AOV)` (`Total Sales / Distinct Orders`)
  - `Average Shipping Duration` (days between `Order Date` and `Ship Date`)
- **5 Interactive Report Pages:**
  1. **Executive Overview:** Top KPI row, monthly Sales & Profit trendline, regional sales, profit by category (with negative profit clearly highlighted), and segment breakdown.
  2. **Product Performance:** Sub-category profit ranking, Discount vs Profit scatter plot, and full sub-category performance matrix.
  3. **Regional Analysis:** Regional KPI summary table and Top 10 States by Sales.
  4. **Customer Insights:** Segment performance matrix and Top 12 Customers by Sales.
  5. **Order & Shipping:** Distinct orders by Ship Mode and shipping duration box plots.
- **Synthetic Sample Data Generator:** Includes a built-in order-line grain dataset generator (`data/sample_superstore.csv`) for immediate local testing and demos.
- **Reproducible Exports:** Export filtered dashboard data as CSV (`superstore_filtered_export.csv`).

## Tech Stack
- **Python 3.10+**
- **Pandas & NumPy** (Order-line grain aggregation & KPI measures)
- **Matplotlib & Seaborn** (Midnight Indigo dark-theme BI visualisations)
- **Streamlit** (Multi-page interactive BI dashboard)
- **Pytest** (Distinct-order, margin, and AOV unit tests)

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run automated tests
```bash
python -m pytest
```

### 3. Launch the app
```bash
streamlit run app.py
```

## Project Structure
- `app.py` — Streamlit BI dashboard UI with custom glassmorphic navigation
- `src/` — Modular backend (`config.py`, `data_loader.py`, `model_measures.py`, `exporter.py`)
- `tests/test_superstore.py` — Pytest test suite