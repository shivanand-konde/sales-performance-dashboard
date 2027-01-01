-- Run after importing the cleaned sales_transactions.csv into public.sales_transactions.
-- All revenue is in GBP; table contains completed positive sales lines only.
-- 1. Executive KPIs
SELECT ROUND(SUM(revenue),2) AS total_transaction_revenue_gbp,
       ROUND(SUM(revenue) FILTER (WHERE line_category='Merchandise'),2) AS merchandise_revenue_gbp,
       ROUND(SUM(revenue) FILTER (WHERE line_category='Ancillary/adjustment'),2) AS ancillary_adjustment_revenue_gbp,
       COUNT(DISTINCT invoice_no) AS total_orders,
       SUM(quantity) AS total_units_sold,
       COUNT(DISTINCT customer_id) AS identified_customers,
       ROUND(SUM(revenue) FILTER (WHERE line_category='Merchandise') / NULLIF(COUNT(DISTINCT invoice_no) FILTER (WHERE line_category='Merchandise'),0),2) AS merchandise_average_order_value_gbp
FROM sales_transactions;

-- 2. Monthly sales trend
SELECT DATE_TRUNC('month',invoice_date)::date AS sales_month,
       ROUND(SUM(revenue),2) AS revenue_gbp,
       COUNT(DISTINCT invoice_no) AS orders, SUM(quantity) AS units_sold
FROM sales_transactions GROUP BY 1 ORDER BY 1;

-- 3. Top 10 countries
SELECT country, ROUND(SUM(revenue),2) AS revenue_gbp,
       COUNT(DISTINCT invoice_no) AS orders, SUM(quantity) AS units_sold
FROM sales_transactions GROUP BY country ORDER BY revenue_gbp DESC LIMIT 10;

-- 4. Top 10 products
SELECT stock_code, description, ROUND(SUM(revenue),2) AS revenue_gbp,
       SUM(quantity) AS units_sold, COUNT(DISTINCT invoice_no) AS orders
FROM sales_transactions WHERE line_category='Merchandise' GROUP BY stock_code,description ORDER BY revenue_gbp DESC LIMIT 10;

-- 5. Sales by weekday
SELECT day_name, ROUND(SUM(revenue),2) AS revenue_gbp,
       COUNT(DISTINCT invoice_no) AS orders
FROM sales_transactions GROUP BY day_name
ORDER BY CASE day_name WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3
 WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 WHEN 'Sunday' THEN 7 ELSE 8 END;

-- 6. Sales by hour
SELECT hour, ROUND(SUM(revenue),2) AS revenue_gbp,
       COUNT(DISTINCT invoice_no) AS orders
FROM sales_transactions GROUP BY hour ORDER BY hour;

-- 7. Average order value by country
WITH orders AS (
  SELECT country,invoice_no,SUM(revenue) AS order_revenue
  FROM sales_transactions GROUP BY country,invoice_no
)
SELECT country,COUNT(*) AS orders,ROUND(AVG(order_revenue),2) AS average_order_value_gbp
FROM orders GROUP BY country ORDER BY average_order_value_gbp DESC;

-- 8. Month-over-month revenue change
WITH monthly AS (
  SELECT DATE_TRUNC('month',invoice_date)::date AS sales_month,SUM(revenue) AS revenue_gbp
  FROM sales_transactions GROUP BY 1
), previous AS (
  SELECT sales_month,revenue_gbp,LAG(revenue_gbp) OVER(ORDER BY sales_month) AS prev_revenue
  FROM monthly
)
SELECT sales_month,ROUND(revenue_gbp,2) AS revenue_gbp,ROUND(prev_revenue,2) AS previous_month_revenue_gbp,
       ROUND(100*(revenue_gbp-prev_revenue)/NULLIF(prev_revenue,0),2) AS revenue_mom_change_pct
FROM previous ORDER BY sales_month;

-- 9. Basic data validation
SELECT COUNT(*) AS sales_lines,
       COUNT(*) FILTER(WHERE quantity<=0) AS non_positive_quantity_lines,
       COUNT(*) FILTER(WHERE unit_price<=0) AS non_positive_price_lines,
       COUNT(*) FILTER(WHERE revenue<>ROUND(quantity*unit_price,2)) AS revenue_mismatch_lines
FROM sales_transactions;
