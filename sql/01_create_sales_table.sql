-- Import data/processed/sales_transactions.csv after running the Python pipeline.
CREATE TABLE IF NOT EXISTS sales_transactions (
    invoice_no VARCHAR(20) NOT NULL,
    stock_code VARCHAR(30),
    description TEXT,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    invoice_date TIMESTAMP NOT NULL,
    unit_price NUMERIC(12,4) NOT NULL CHECK (unit_price > 0),
    customer_id VARCHAR(20),
    country VARCHAR(100),
    revenue NUMERIC(14,4) NOT NULL CHECK (revenue >= 0),
    line_category VARCHAR(40) NOT NULL,
    year SMALLINT,
    month_number SMALLINT,
    month_name VARCHAR(10),
    year_month CHAR(7),
    day_name VARCHAR(12),
    hour SMALLINT
);
CREATE INDEX IF NOT EXISTS idx_sales_invoice_date ON sales_transactions(invoice_date);
CREATE INDEX IF NOT EXISTS idx_sales_country ON sales_transactions(country);
CREATE INDEX IF NOT EXISTS idx_sales_product ON sales_transactions(stock_code);
CREATE INDEX IF NOT EXISTS idx_sales_invoice ON sales_transactions(invoice_no);
