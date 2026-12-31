"""Clean Online Retail transactions and separate sales from cancellations/returns."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "Online Retail.xlsx"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
COLUMN_MAP = {"InvoiceNo":"invoice_no","StockCode":"stock_code","Description":"description","Quantity":"quantity","InvoiceDate":"invoice_date","UnitPrice":"unit_price","CustomerID":"customer_id","Country":"country"}
REQUIRED_COLUMNS = list(COLUMN_MAP)
NON_MERCHANDISE_CODES = {"DOT","POST","M","AMAZONFEE","B","BANK CHARGES","C2","D","CRUK"}
NON_MERCHANDISE_DESCRIPTIONS = {"DOTCOM POSTAGE","POSTAGE","MANUAL","AMAZON FEE","ADJUST BAD DEBT","BANK CHARGES","CARRIAGE","NEXT DAY CARRIAGE","PACKING CHARGE","DISCOUNT"}
OUTPUT_COLUMNS = ["invoice_no","stock_code","description","quantity","invoice_date","unit_price","customer_id","country","revenue","line_category","year","month_number","month_name","year_month","day_name","hour"]

def prepare_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Return clean sales, cancellation/return rows, and data-quality summary."""
    missing = [c for c in REQUIRED_COLUMNS if c not in raw_df.columns]
    if missing:
        raise ValueError(f"Source workbook is missing required columns: {missing}")
    initial_rows = int(len(raw_df))
    df = raw_df[REQUIRED_COLUMNS].copy()
    duplicate_rows = int(df.duplicated().sum())
    df = df.drop_duplicates().rename(columns=COLUMN_MAP).copy()
    for col in ("invoice_no","stock_code","description","country"):
        df[col] = df[col].astype("string").str.strip()
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce").round().astype("Int64").astype("string")
    invalid_key = df["invoice_no"].isna() | df["invoice_date"].isna()
    invalid_key_rows = int(invalid_key.sum())
    df = df.loc[~invalid_key].copy()
    cancellation_mask = df["invoice_no"].str.upper().str.startswith("C", na=False) | df["quantity"].lt(0)
    cancellations = df.loc[cancellation_mask].copy()
    cancellations["transaction_type"] = "Cancellation/return"
    cancellations["line_amount"] = cancellations["quantity"] * cancellations["unit_price"]
    candidates = df.loc[~cancellation_mask].copy()
    valid = candidates["quantity"].gt(0) & candidates["unit_price"].gt(0)
    excluded_non_sales = int((~valid).sum())
    sales = candidates.loc[valid].copy()
    sales["description"] = sales["description"].fillna("Unknown product").replace("", "Unknown product")
    sales["stock_code"] = sales["stock_code"].fillna("Unknown")
    sales["country"] = sales["country"].fillna("Unknown")
    sales["revenue"] = (sales["quantity"] * sales["unit_price"]).round(2)
    # Known fees/adjustments remain in transaction revenue but are separated from merchandise rankings.
    code_upper = sales["stock_code"].str.upper()
    desc_upper = sales["description"].str.upper()
    ancillary = code_upper.isin(NON_MERCHANDISE_CODES) | desc_upper.isin(NON_MERCHANDISE_DESCRIPTIONS)
    sales["line_category"] = ancillary.map({True: "Ancillary/adjustment", False: "Merchandise"})
    sales["year"] = sales["invoice_date"].dt.year.astype("int64")
    sales["month_number"] = sales["invoice_date"].dt.month.astype("int64")
    sales["month_name"] = sales["invoice_date"].dt.strftime("%b")
    sales["year_month"] = sales["invoice_date"].dt.strftime("%Y-%m")
    sales["day_name"] = sales["invoice_date"].dt.day_name()
    sales["hour"] = sales["invoice_date"].dt.hour.astype("int64")
    sales = sales[OUTPUT_COLUMNS].sort_values(["invoice_date","invoice_no","stock_code"]).reset_index(drop=True)
    cancellations["description"] = cancellations["description"].fillna("Unknown product").replace("", "Unknown product")
    cancellations["stock_code"] = cancellations["stock_code"].fillna("Unknown")
    cancellations["country"] = cancellations["country"].fillna("Unknown")
    cancellations = cancellations[["invoice_no","stock_code","description","quantity","invoice_date","unit_price","customer_id","country","transaction_type","line_amount"]].sort_values(["invoice_date","invoice_no","stock_code"]).reset_index(drop=True)
    quality = {"source_rows":initial_rows,"exact_duplicate_rows_removed":duplicate_rows,"rows_missing_invoice_or_date_removed":invalid_key_rows,"cancellation_or_return_rows_separated":int(len(cancellations)),"other_nonpositive_or_invalid_sales_rows_excluded":excluded_non_sales,"clean_sales_rows":int(len(sales)),"sales_rows_missing_customer_id":int(sales["customer_id"].isna().sum()),"sales_rows_with_unknown_description":int(sales["description"].eq("Unknown product").sum()),"merchandise_sales_rows":int(sales["line_category"].eq("Merchandise").sum()),"ancillary_adjustment_sales_rows":int(sales["line_category"].eq("Ancillary/adjustment").sum()),"ancillary_adjustment_sales_gbp":round(float(sales.loc[sales["line_category"].eq("Ancillary/adjustment"),"revenue"].sum()),2),"currency":"GBP","sales_rule":"Invoice number does not start with C; quantity > 0; unit price > 0; invoice and date are present.","ancillary_rule":"Known postage, fee, manual-entry and adjustment codes/descriptions are classified separately; they remain included in total positive transaction revenue but are excluded from physical merchandise product rankings."}
    return sales, cancellations, quality

def clean_workbook(input_path: Path = RAW_FILE) -> dict[str, Any]:
    if not input_path.exists():
        raise FileNotFoundError(f"Raw workbook not found at {input_path}. Run `python -m src.download_data` first.")
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    raw_df = pd.read_excel(input_path, engine="openpyxl")
    sales, cancellations, quality = prepare_data(raw_df)
    sales.to_csv(PROCESSED_DIR / "sales_transactions.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
    cancellations.to_csv(PROCESSED_DIR / "cancellation_return_transactions.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
    (PROCESSED_DIR / "data_quality_summary.json").write_text(json.dumps(quality, indent=2), encoding="utf-8")
    print(f"Clean sales rows: {len(sales):,}")
    print(f"Cancellation/return rows separated: {len(cancellations):,}")
    return quality

if __name__ == "__main__":
    clean_workbook()
