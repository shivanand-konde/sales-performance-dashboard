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
    df = pd.read_csv(sales_path, parse_dates=["invoice_date"])
    if df.empty:
        raise ValueError("The cleaned sales dataset is empty.")
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    total_revenue = float(df["revenue"].sum())
    total_orders = int(df["invoice_no"].nunique())
    merchandise = df.loc[df["line_category"].eq("Merchandise")].copy()
    ancillary = df.loc[df["line_category"].eq("Ancillary/adjustment")].copy()
    kpis = {"total_sales_gbp":round(total_revenue,2),"total_orders":total_orders,"total_units_sold":int(df["quantity"].sum()),"unique_identified_customers":int(df["customer_id"].dropna().nunique()),"average_order_value_gbp":round(total_revenue/total_orders,2) if total_orders else 0,"average_revenue_per_line_gbp":round(float(df["revenue"].mean()),2),"merchandise_sales_gbp":round(float(merchandise["revenue"].sum()),2),"ancillary_adjustment_sales_gbp":round(float(ancillary["revenue"].sum()),2),"first_invoice_date":str(df["invoice_date"].min().date()),"last_invoice_date":str(df["invoice_date"].max().date()),"currency":"GBP","customer_count_note":"Distinct non-null CustomerID values only; rows without CustomerID remain in sales totals."}
    (REPORTS_DIR / "kpi_summary.json").write_text(json.dumps(kpis,indent=2),encoding="utf-8")
    df["year_month"] = df["invoice_date"].dt.strftime("%Y-%m")
    monthly = df.groupby("year_month",as_index=False).agg(revenue_gbp=("revenue","sum"),orders=("invoice_no","nunique"),units_sold=("quantity","sum")).sort_values("year_month")
    monthly.to_csv(REPORTS_DIR / "monthly_sales.csv",index=False)
    country = df.groupby("country",as_index=False).agg(revenue_gbp=("revenue","sum"),orders=("invoice_no","nunique"),units_sold=("quantity","sum")).sort_values("revenue_gbp",ascending=False)
    country.to_csv(REPORTS_DIR / "country_sales.csv",index=False)
    products = merchandise.groupby(["stock_code","description"],as_index=False).agg(revenue_gbp=("revenue","sum"),units_sold=("quantity","sum"),orders=("invoice_no","nunique")).sort_values("revenue_gbp",ascending=False)
    products.to_csv(REPORTS_DIR / "product_sales.csv",index=False)
    products.head(10).to_csv(REPORTS_DIR / "top_10_products.csv",index=False)
    weekday_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    weekday = df.groupby("day_name",as_index=False).agg(revenue_gbp=("revenue","sum"),orders=("invoice_no","nunique"))
    weekday["day_name"] = pd.Categorical(weekday["day_name"],categories=weekday_order,ordered=True)
    weekday.sort_values("day_name").to_csv(REPORTS_DIR / "weekday_sales.csv",index=False)
    df.groupby("hour",as_index=False).agg(revenue_gbp=("revenue","sum"),orders=("invoice_no","nunique")).to_csv(REPORTS_DIR / "hourly_sales.csv",index=False)
    plt.figure(figsize=(11,5.5)); plt.plot(monthly["year_month"],monthly["revenue_gbp"],marker="o",linewidth=2)
    plt.title("Monthly Sales Revenue"); plt.xlabel("Invoice month"); plt.ylabel("Revenue (GBP)")
    plt.xticks(rotation=45,ha="right"); plt.grid(axis="y",alpha=.25); plt.tight_layout()
    plt.savefig(FIGURES_DIR/"monthly_sales_trend.png",dpi=160); plt.close()
    top_countries = country.head(10).sort_values("revenue_gbp")
    plt.figure(figsize=(10,6)); plt.barh(top_countries["country"],top_countries["revenue_gbp"])
    plt.title("Top 10 Countries by Sales Revenue"); plt.xlabel("Revenue (GBP)"); plt.ylabel("Country")
    plt.tight_layout(); plt.savefig(FIGURES_DIR/"top_10_countries.png",dpi=160); plt.close()
    top_products = products.head(10).sort_values("revenue_gbp")
    plt.figure(figsize=(11,6)); plt.barh(top_products["description"].astype(str).str.slice(0,38),top_products["revenue_gbp"])
    plt.title("Top 10 Merchandise Products by Revenue"); plt.xlabel("Revenue (GBP)"); plt.ylabel("Product")
    plt.tight_layout(); plt.savefig(FIGURES_DIR/"top_10_products.png",dpi=160); plt.close()
    plt.figure(figsize=(10,5)); plt.bar(weekday["day_name"].astype(str),weekday["revenue_gbp"])
    plt.title("Sales Revenue by Day of Week"); plt.xlabel("Day of week"); plt.ylabel("Revenue (GBP)")
    plt.xticks(rotation=30,ha="right"); plt.tight_layout()
    plt.savefig(FIGURES_DIR/"weekday_sales.png",dpi=160); plt.close()
    print("Analysis completed. Summary outputs saved in reports.")
    print(json.dumps(kpis,indent=2))
    return kpis

if __name__ == "__main__":
    create_analysis()
