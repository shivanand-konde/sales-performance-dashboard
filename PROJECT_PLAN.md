# Sales Performance Dashboard — project plan

## Business objective
Turn invoice-line transactions into a clear view of historical sales performance. The analysis should help a business stakeholder understand revenue, order volume, customer coverage, product mix, country contribution, and timing patterns.

## Questions to answer
1. What is the total gross sales value in GBP after the documented cleaning rules?
2. How does revenue change month by month?
3. Which products contribute the most revenue and units sold?
4. Which countries contribute the most sales?
5. How many distinct invoices are present, and what is average order value?
6. Which weekdays and hours show higher sales activity?
7. How many invoice lines were marked as cancellations or returns?

## Metrics and definitions
- **Sales revenue (GBP):** Sum of `quantity * unit_price` over positive sales lines after the cleaning rules in `src/clean_data.py`.
- **Orders:** Distinct invoice numbers among included sales lines.
- **Units sold:** Sum of positive quantities among included sales lines.
- **Identified customers:** Distinct non-null `CustomerID` values. Rows without a customer ID remain in sales revenue and order metrics.
- **Average order value (GBP):** Sales revenue divided by distinct orders.
- **Cancellation/return lines:** Rows with invoice numbers beginning with `C` or negative quantities. They are reported separately and are not deducted from the sales KPI in this initial version.

## Work stages
1. Download and profile the original workbook.
2. Clean transaction lines and document exclusions.
3. Generate KPI summaries, grouped analyses and charts with Python.
4. Load the cleaned sales table into PostgreSQL and run business queries.
5. Build an Excel PivotTable dashboard.
6. Build a three-page Power BI report using the supplied DAX measures and dashboard guide.
7. Validate outputs, document findings and publish the finished portfolio project.

## Important interpretation rule
This dataset has no product cost, shipping cost, operating expense, or margin fields. Do not describe revenue as profit or infer profitability from these data.
