# Data dictionary

The original UCI Online Retail workbook contains these source fields:

| Source field | Meaning | Project use |
|---|---|---|
| InvoiceNo | Invoice / transaction identifier; values beginning with `C` indicate cancellation | Order ID; cancellations separated |
| StockCode | Product/item identifier | Product grouping |
| Description | Product/item name | Product labels |
| Quantity | Number of units on the invoice line | Units sold; negative values separated as returns |
| InvoiceDate | Date and time the transaction was generated | Trend, weekday and hour analysis |
| UnitPrice | Unit price in sterling | Revenue calculation |
| CustomerID | Customer identifier; may be missing | Distinct identified customer KPI |
| Country | Customer's country | Geographic breakdown |

## Derived fields

| Field | Definition |
|---|---|
| revenue | `quantity * unit_price` for included positive sales lines |
| line_category | `Merchandise` or `Ancillary/adjustment`, based on documented fee and adjustment stock codes/descriptions |
| year | Calendar year from InvoiceDate |
| month_number / month_name | Month number and abbreviated month name |
| year_month | Calendar month in `YYYY-MM` format |
| day_name | Weekday name from InvoiceDate |
| hour | Hour component of InvoiceDate |

Currency is GBP. Source period: 1 December 2010 through 9 December 2011.
