# PostgreSQL workflow

1. Run the Python pipeline to create `data/processed/sales_transactions.csv`.
2. In pgAdmin, create a database named `sales_performance`.
3. Open and execute `01_create_sales_table.sql`.
4. Right-click `public.sales_transactions` > Import/Export Data > Import. Select the cleaned CSV; choose CSV, Header = Yes, delimiter = comma, quote = `"`. Ensure CSV column order matches the table.
5. Execute `02_business_analysis_queries.sql` query by query.

The SQL scripts are prepared; only describe them as executed after you run them in PostgreSQL and verify their results.
