# Power BI dashboard build guide

## Import and model
1. Run `python -m src.run_pipeline`.
2. In Power BI Desktop, Get Data > Text/CSV and import `data/processed/sales_transactions.csv`; name the table `Sales`.
3. Set invoice_date to Date/Time, quantity to Whole Number, and unit_price/revenue to Decimal Number.
4. Add the `Sales Date` calculated column and `Calendar` table from `SalesMeasures.dax`.
5. Create a one-to-many, single-direction relationship from `Calendar[Date]` to `Sales[Sales Date]`.
6. Mark Calendar as the Date table. Sort Calendar[Month] by Month Number and Year Month ascending.
7. Add the remaining measures from SalesMeasures.dax. Format GBP measures as currency.

## Page 1 — Executive Overview
- KPI cards: Total Transaction Revenue, Merchandise Sales, Ancillary/Adjustment Sales, Total Orders, Total Units Sold, Identified Customers, Merchandise Average Order Value.
- Line chart: Calendar[Year Month] by Total Sales GBP.
- Bar chart: country by Total Sales GBP (Top N = 10).
- Bar chart: description by Total Sales GBP (Top N = 10); visual filter `line_category = Merchandise`.
- Slicers: Calendar[Year], country, description.

## Page 2 — Product and Geography
- Top products by revenue and units sold.
- Country revenue ranking.
- Matrix: country and description with Total Sales GBP and Total Units Sold.
- Slicers: country, description, calendar year.

## Page 3 — Time Trends
- Monthly revenue and Sales MoM Change %.
- Sales by day name and hour.
- Date slicer and year/month filters.

## Interpretation notes
- Historical data covers 1 Dec 2010 to 9 Dec 2011, not current trading performance.
- Revenue = quantity * unit_price in GBP.
- Sales fact table excludes invoice numbers starting with C, non-positive quantities, and non-positive prices. Cancellation/return lines are kept separately and are not subtracted from gross sales in this first dashboard version.
- Identified Customers excludes missing CustomerID; sales/order totals keep those transactions.
- Merchandise / ancillary classification is a documented heuristic for a small list of known fee, postage and adjustment codes; all positive transaction lines remain included in total transaction revenue.
- Product visuals should be filtered to `line_category = Merchandise`.
- Do not call revenue profit: the dataset has no cost or expense field.
- This repository contains DAX and instructions; the Power BI .pbix must be built and verified in Power BI Desktop.
