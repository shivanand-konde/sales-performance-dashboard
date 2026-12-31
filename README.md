# Sales Performance Dashboard

A Data Analyst portfolio project exploring historical online retail transactions to identify sales trends, top-performing products and countries, order patterns, and customer purchasing behaviour.

## Project scope
This is **one project** with one business objective: analyse retail sales performance and communicate the findings through Excel, PostgreSQL, and Power BI. Python and pandas support the repeatable data preparation and analysis workflow.

## Dataset
- **Name:** Online Retail
- **Source:** UCI Machine Learning Repository
- **Official page:** https://archive.ics.uci.edu/dataset/352/online-retail
- **DOI:** https://doi.org/10.24432/C5BW33
- **Attribution:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository.
- **License:** CC BY 4.0
- **Period:** 1 December 2010 – 9 December 2011
- **Currency:** GBP

The source workbook is downloaded by the project script and is not committed to GitHub.

## Tools
Python, pandas, Excel, PostgreSQL, Power BI, DAX, matplotlib, pytest.

## Repository structure
```text
sales-performance-dashboard/
├── data/                 # Raw and processed data (kept out of Git)
├── docs/                 # Excel workflow and data dictionary
├── powerbi/              # DAX measures and dashboard build guide
├── reports/              # Generated KPIs, summaries and charts
├── sql/                  # PostgreSQL schema and analysis queries
├── src/                  # Download, cleaning and analysis pipeline
├── tests/                # Data-cleaning tests
├── .github/workflows/    # Automated tests and analysis build
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## Run locally (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.run_pipeline
```

The pipeline downloads the official workbook, removes exact duplicate rows, parses dates and numeric fields, separates cancellation/return lines, creates a completed-sales dataset, and generates KPI summaries and charts.

## Cleaning rules
- Keep rows with a valid invoice number and invoice date.
- Remove exact duplicate transaction rows.
- Separate cancellation invoices (invoice number starts with C) and negative-quantity return lines.
- Define completed sales as rows with quantity > 0 and unit price > 0.
- Retain otherwise-valid sales with a missing CustomerID so sales totals are not understated; distinct-customer measures exclude missing IDs.
- Calculate line revenue as quantity × unit price in GBP.
- Do not interpret revenue as profit: the source has no cost or expense fields.

## Analysis questions
1. What are total sales, orders, units sold, identified customers, and average order value?
2. How does revenue change month by month?
3. Which countries and products contribute the most revenue?
4. Which days and hours show higher sales activity?
5. How do cancellation and return lines compare with completed sales?

## Build the dashboard
- **Excel:** follow `docs/EXCEL_ANALYSIS_GUIDE.md`.
- **PostgreSQL:** run the table script, import the cleaned CSV, then run the analysis queries in `sql/`.
- **Power BI:** follow `powerbi/DASHBOARD_BUILD_GUIDE.md` and use `powerbi/SalesMeasures.dax`.

The Power BI `.pbix` must be built and checked in Power BI Desktop. This repository provides the data workflow, SQL, DAX and build instructions—not a prebuilt or published Power BI report.

## Tests
```bash
pytest -q
```

## Limitations and honest reporting
This is historical public sample data, not current company data or a real client engagement. Gross sales in the first version exclude separately identified cancellations/returns; they are not subtracted from the sales KPI. SQL scripts must be executed in PostgreSQL before describing them as run. The interactive dashboard must be created and validated in Power BI Desktop before presenting the project as fully completed.
