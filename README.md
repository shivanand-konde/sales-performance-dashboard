# Sales Performance Dashboard

A Data Analyst portfolio project analysing historical retail transactions to understand sales performance, product contribution, geographic trends, and customer purchasing patterns.

**Project focus:** Excel, PostgreSQL, Power BI, supported by a reproducible Python and pandas workflow.

## Dataset

This project uses the **Online Retail** dataset from the UCI Machine Learning Repository.

- Official dataset page: https://archive.ics.uci.edu/dataset/352/online-retail
- DOI: https://doi.org/10.24432/C5BW33
- Attribution: Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository.
- License: CC BY 4.0
- Source period: 1 December 2010 – 9 December 2011
- Currency: GBP (£)

The workbook is downloaded from the official UCI archive by the Python workflow. Raw and transaction-level processed data are excluded from GitHub.

## Business questions

1. What is the total positive transaction revenue and how much is merchandise versus ancillary/adjustment activity?
2. Which months show the strongest merchandise sales?
3. Which products contribute the most merchandise revenue and units?
4. Which countries contribute the most transaction revenue?
5. How do sales vary by weekday and hour?
6. How many cancellations and return lines are present?

## Tools

Python, pandas, Excel, PostgreSQL, Power BI, DAX, matplotlib, pytest.

## Repository structure

```text
sales-performance-dashboard/
├── data/                 # Dataset instructions and data dictionary
├── docs/                 # Excel analysis and dashboard guide
├── powerbi/              # DAX measures and Power BI build guide
├── reports/              # Aggregated KPI tables and executive summary
├── sql/                  # PostgreSQL table and business queries
├── src/                  # Download, cleaning and analysis pipeline
├── tests/                # Automated data-cleaning tests
├── .github/workflows/    # Automated tests and analysis build
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## Run the Python workflow

Python 3.10+ is recommended.

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.run_pipeline
pytest -q
```

The pipeline downloads the official workbook, removes exact duplicate rows, parses dates and numeric fields, separates cancellation/return lines, classifies known non-merchandise charges, creates the cleaned sales file, and generates aggregate reports and charts.

## Cleaning and metric definitions

- Exact duplicate transaction rows are removed.
- Rows without an invoice number or invoice date are excluded.
- Cancellation invoices (invoice number begins with `C`) and negative-quantity return lines are separated.
- Positive transaction lines require quantity > 0 and unit price > 0.
- Valid sales lines with missing CustomerID are retained in sales totals; distinct identified-customer counts exclude null IDs.
- Line value is calculated as quantity × unit price in GBP.
- Known postage, fee, manual-entry and adjustment codes/descriptions are classified as `Ancillary/adjustment`. These lines remain in total positive transaction revenue but are excluded from physical merchandise product rankings. This is a documented heuristic and should be validated against business rules.
- Cancellation/return amounts are reported separately and are not subtracted from positive sales metrics in this first version.

## Results from the full source dataset

The automated pipeline was run against the full UCI workbook (541,909 source rows).

| KPI | Result |
|---|---:|
| Positive transaction revenue | £10,642,110.80 |
| Merchandise sales revenue | £10,246,663.18 |
| Ancillary/adjustment value | £395,447.62 |
| Positive transaction invoices | 19,960 |
| Merchandise invoices | 19,775 |
| Units on positive transaction lines | 5,572,420 |
| Distinct identified customers | 4,338 |
| Merchandise average order value | £518.16 |
| Cancellation/return lines (reported separately) | 10,587 |
| Cancellation/return line amount | -£893,979.73 |

### Initial business observations

- The United Kingdom contributes approximately **84.59%** of positive transaction revenue.
- November 2011 is the strongest complete month for merchandise sales at approximately **£1.45 million**.
- The highest merchandise product by revenue is **REGENCY CAKESTAND 3 TIER**, at approximately **£174,156.54**.
- One unusually large transaction for **PAPER CRAFT , LITTLE BIRDIE** (80,995 units on one invoice) is retained and flagged for investigation rather than silently removed.
- December 2011 contains data only through 9 December and is therefore a partial month.

Detailed figures and caveats are in [reports/EXECUTIVE_SUMMARY.md](reports/EXECUTIVE_SUMMARY.md).

## Excel, SQL and Power BI

- **Excel:** follow [docs/EXCEL_ANALYSIS_GUIDE.md](docs/EXCEL_ANALYSIS_GUIDE.md) to create PivotTables, charts and slicers.
- **PostgreSQL:** run the table script, import the cleaned CSV, then execute [sql/02_business_analysis_queries.sql](sql/02_business_analysis_queries.sql).
- **Power BI:** follow [powerbi/DASHBOARD_BUILD_GUIDE.md](powerbi/DASHBOARD_BUILD_GUIDE.md) and use [powerbi/SalesMeasures.dax](powerbi/SalesMeasures.dax).

The repository currently includes the SQL scripts, DAX measures and dashboard instructions. PostgreSQL execution and the interactive Power BI `.pbix` still need to be completed and validated in their respective applications.

## Validation

Run unit tests:

```bash
pytest -q
```

GitHub Actions also runs automated tests and a full data-analysis build when relevant source files change.

## Limitations

- This is historical public sample data from one UK-based online retailer, not current company data or a real client engagement.
- The dataset has no product cost, shipping cost, operating expenses or margin fields. The project analyses revenue, not profit.
- About 25.18% of positive sales rows have no CustomerID; distinct customer counts include only identified customers.
- Ancillary/adjustment classification uses a transparent list of known codes and descriptions and is not a full accounting classification.
- Cancellation/return amounts are displayed separately and are not netted from positive sales.
- December 2011 is a partial month.
