"""Create sales KPIs, business summaries, and charts from cleaned transactions."""
from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

def create_analysis(sales_file: Path | None = None) -> dict:
    sales_path = sales_file or (PROCESSED_DIR / "sales_transactions.csv")
    if not sales_path.exists():
        raise FileNotFoundError("Cleaned sales CSV not found. Run `python -m src.clean_data` first.")
    df = pd.read_csv(sales_path, parse_dates=["invoice_date"], low_memory=False)
    if df.empty:
        raise ValueError("The cleaned sales dataset is empty.")
    required = {"invoice_no","country","revenue","quantity","customer_id","invoice_date","line_category","day_name","hour"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Cleaned sales file is missing required columns: {sorted(missing)}. Rerun the latest cleaning pipeline.")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    merchandise = df.loc[df["line_category"].eq("Merchandise")].copy()
    ancillary = df.loc[df["line_category"].eq("Ancillary/adjustment")].copy()
    total_revenue = float(df["revenue"].sum())
    merchandise_revenue = float(merchandise["revenue"].sum())
    ancillary_revenue = float(ancillary["revenue"].sum())
    total_orders = int(df["invoice_no"].nunique())
    merchandise_orders = int(merchandise["invoice_no"].nunique())
    merchandise_order_values = merchandise.groupby("invoice_no")["revenue"].sum()

    kpis = {
        "total_transaction_revenue_gbp": round(total_revenue, 2),
        "merchandise_sales_gbp": round(merchandise_revenue, 2),
        "ancillary_adjustment_sales_gbp": round(ancillary_revenue, 2),
        "total_orders": total_orders,
        "merchandise_orders": merchandise_orders,
        "total_units_sold": int(df["quantity"].sum()),
        "unique_identified_customers": int(df["customer_id"].dropna().nunique()),
        "merchandise_average_order_value_gbp": round(float(merchandise_order_values.mean()), 2) if merchandise_orders else 0,
        "average_positive_transaction_value_per_order_gbp": round(total_revenue / total_orders, 2) if total_orders else 0,
        "average_transaction_line_value_gbp": round(float(df["revenue"].mean()), 2),
        "first_invoice_date": str(df["invoice_date"].min().date()),
        "last_invoice_date": str(df["invoice_date"].max().date()),
        "currency": "GBP",
        "customer_count_note": "Distinct non-null CustomerID values only; rows without CustomerID remain included in transaction and merchandise revenue.",
        "revenue_note": "Positive invoice lines only. Cancellation/return lines are reported separately and are not netted from these sales KPIs."
    }
    (REPORTS_DIR / "kpi_summary.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    df["year_month"] = df["invoice_date"].dt.strftime("%Y-%m")
    monthly = df.groupby("year_month", as_index=False).agg(
        total_transaction_revenue_gbp=("revenue", "sum"),
        merchandise_sales_gbp=("revenue", lambda s: float(s[df.loc[s.index, "line_category"].eq("Merchandise")].sum())),
        ancillary_adjustment_sales_gbp=("revenue", lambda s: float(s[df.loc[s.index, "line_category"].eq("Ancillary/adjustment")].sum())),
        orders=("invoice_no", "nunique"),
        units_sold=("quantity", "sum"),
    ).sort_values("year_month")
    monthly.to_csv(REPORTS_DIR / "monthly_sales.csv", index=False)

    country = df.groupby("country", as_index=False).agg(
        total_transaction_revenue_gbp=("revenue", "sum"),
        orders=("invoice_no", "nunique"),
        units_sold=("quantity", "sum"),
    )
    country_merch = merchandise.groupby("country", as_index=False).agg(merchandise_sales_gbp=("revenue", "sum"))
    country = country.merge(country_merch, on="country", how="left").fillna({"merchandise_sales_gbp": 0})
    country = country.sort_values("total_transaction_revenue_gbp", ascending=False)
    country.to_csv(REPORTS_DIR / "country_sales.csv", index=False)

    products = merchandise.groupby(["stock_code", "description"], as_index=False).agg(
        revenue_gbp=("revenue", "sum"),
        units_sold=("quantity", "sum"),
        orders=("invoice_no", "nunique"),
    ).sort_values("revenue_gbp", ascending=False)
    products.to_csv(REPORTS_DIR / "product_sales.csv", index=False)
    products.head(10).to_csv(REPORTS_DIR / "top_10_products.csv", index=False)

    if not ancillary.empty:
        ancillary.groupby(["stock_code", "description"], as_index=False).agg(
            revenue_gbp=("revenue", "sum"),
            transaction_lines=("quantity", "size"),
            orders=("invoice_no", "nunique"),
        ).sort_values("revenue_gbp", ascending=False).to_csv(REPORTS_DIR / "ancillary_adjustment_summary.csv", index=False)

    weekday_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    weekday = merchandise.groupby("day_name", as_index=False).agg(
        merchandise_sales_gbp=("revenue", "sum"),
        orders=("invoice_no", "nunique"),
    )
    weekday["day_name"] = pd.Categorical(weekday["day_name"], categories=weekday_order, ordered=True)
    weekday = weekday.sort_values("day_name")
    weekday.to_csv(REPORTS_DIR / "weekday_sales.csv", index=False)

    hourly = merchandise.groupby("hour", as_index=False).agg(
        merchandise_sales_gbp=("revenue", "sum"),
        orders=("invoice_no", "nunique"),
    )
    hourly.to_csv(REPORTS_DIR / "hourly_sales.csv", index=False)

    cancellation_file = PROCESSED_DIR / "cancellation_return_transactions.csv"
    if cancellation_file.exists():
        cancellations = pd.read_csv(cancellation_file, low_memory=False)
        invoice_text = cancellations["invoice_no"].astype("string").str.upper()
        cancellation_summary = {
            "cancellation_return_lines": int(len(cancellations)),
            "lines_with_invoice_number_starting_C": int(invoice_text.str.startswith("C", na=False).sum()),
            "negative_quantity_lines_without_C_prefix": int((~invoice_text.str.startswith("C", na=False) & pd.to_numeric(cancellations["quantity"], errors="coerce").lt(0)).sum()),
            "distinct_C_prefixed_invoices": int(cancellations.loc[invoice_text.str.startswith("C", na=False), "invoice_no"].nunique()),
            "cancellation_return_line_amount_gbp": round(float(pd.to_numeric(cancellations["line_amount"], errors="coerce").sum()), 2),
            "note": "Cancellation/return line amounts are reported separately and are not netted from positive sales KPIs."
        }
        (REPORTS_DIR / "cancellation_return_summary.json").write_text(json.dumps(cancellation_summary, indent=2), encoding="utf-8")

    plt.figure(figsize=(11, 5.5))
    plt.plot(monthly["year_month"], monthly["merchandise_sales_gbp"], marker="o", linewidth=2)
    plt.title("Monthly Merchandise Sales Revenue")
    plt.xlabel("Invoice month")
    plt.ylabel("Revenue (GBP)")
    plt.xticks(rotation=45, ha="right")
    plt.grid(axis="y", alpha=.25)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "monthly_sales_trend.png", dpi=160)
    plt.close()

    top_countries = country.head(10).sort_values("total_transaction_revenue_gbp")
    plt.figure(figsize=(10, 6))
    plt.barh(top_countries["country"], top_countries["total_transaction_revenue_gbp"])
    plt.title("Top 10 Countries by Positive Transaction Revenue")
    plt.xlabel("Revenue (GBP)")
    plt.ylabel("Country")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "top_10_countries.png", dpi=160)
    plt.close()

    top_products = products.head(10).sort_values("revenue_gbp")
    plt.figure(figsize=(11, 6))
    plt.barh(top_products["description"].astype(str).str.slice(0, 38), top_products["revenue_gbp"])
    plt.title("Top 10 Merchandise Products by Revenue")
    plt.xlabel("Revenue (GBP)")
    plt.ylabel("Product")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "top_10_products.png", dpi=160)
    plt.close()

    weekday_plot = weekday.dropna(subset=["day_name"])
    plt.figure(figsize=(10, 5))
    plt.bar(weekday_plot["day_name"].astype(str), weekday_plot["merchandise_sales_gbp"])
    plt.title("Merchandise Sales Revenue by Day of Week")
    plt.xlabel("Day of week")
    plt.ylabel("Revenue (GBP)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "weekday_sales.png", dpi=160)
    plt.close()

    print("Analysis completed. Summary outputs saved in reports.")
    print(json.dumps(kpis, indent=2))
    return kpis

if __name__ == "__main__":
    create_analysis()
