# Executive Summary — Sales Performance Dashboard

## Dataset and scope
The analysis uses the UCI Machine Learning Repository's Online Retail dataset, a historical transaction-level workbook covering **1 December 2010 to 9 December 2011**. Monetary values are in **GBP (£)**. This is public sample data, not current company data or a real client engagement.

## Data preparation
- Source transaction rows: **541,909**
- Exact duplicate rows removed: **5,268**
- Cancellation/return lines separated: **10,587**
- Other non-positive or invalid sales lines excluded: **1,176**
- Clean positive transaction lines: **524,878**
- Merchandise lines: **522,480**
- Ancillary/adjustment lines: **2,398**
- Positive sales lines with missing CustomerID: **132,186 (25.18%)**

Exact duplicate rows were removed. Cancellation lines and negative-quantity return lines were separated from positive transaction lines. Known postage, fee, manual-entry, and adjustment codes/descriptions were flagged as `Ancillary/adjustment`. Those lines remain included in total positive transaction revenue but are excluded from physical merchandise product rankings. The classification is an explicit heuristic for the listed stock codes/descriptions, not a complete accounting classification.

## Headline performance

| KPI | Result |
|---|---:|
| Total positive transaction revenue | £10,642,110.80 |
| Merchandise sales revenue | £10,246,663.18 |
| Ancillary/adjustment value | £395,447.62 |
| Positive transaction invoices | 19,960 |
| Merchandise invoices | 19,775 |
| Units sold | 5,572,420 |
| Distinct identified customers | 4,338 |
| Merchandise average order value | £518.16 |

The merchandise average order value is merchandise revenue divided by invoices containing merchandise lines. Overall positive transaction revenue also includes ancillary charges. Customer counts exclude missing CustomerID values, while sales totals retain otherwise valid transactions with missing IDs.

## Findings
1. **United Kingdom concentration:** the UK accounts for **84.59%** of positive transaction revenue (including ancillary/adjustment lines). The next largest countries are the Netherlands and EIRE.
2. **Strongest merchandise month:** November 2011 recorded **£1,451,703.48** in merchandise sales. December 2011 is partial (data ends 9 December), so its monthly value should not be compared directly with complete months.
3. **Top merchandise product by revenue:** REGENCY CAKESTAND 3 TIER (22423) generated **£174,156.54** across 1,988 invoices.
4. **Review a large product transaction:** `PAPER CRAFT , LITTLE BIRDIE` shows **80,995 units** and **£168,469.60** in a single invoice. It is retained in the analysis but should be investigated as a potential data anomaly before drawing operational conclusions.
5. **Cancellation/return lines:** 10,587 lines carry a combined line amount of **£-893,979.73**. They are reported separately, not netted from positive-sales KPIs, because the correct accounting treatment and invoice matching need validation.

## Business recommendations to investigate
- Monitor the UK's revenue concentration and compare growth opportunities in other countries.
- Review top merchandise products by both revenue and order count, not revenue alone.
- Investigate unusual high-quantity invoice lines before using them for replenishment or product strategy.
- Track cancellations/returns alongside positive sales and define a verified net-sales rule with the business.
- Use complete months for time comparisons or explicitly flag partial periods.

## Limitations
- This is historical public sample data from one UK-based online retailer and may not represent today's retail market.
- No product cost, shipping cost, operating expense, or margin fields are included. The analysis reports revenue, not profit.
- About 25.18% of positive transaction rows have no CustomerID; distinct customer counts therefore cover identified customers only.
- Ancillary classification is based on a transparent list of known fee/postage/adjustment codes and descriptions and should be validated against source business rules.
- Cancellation/return total is displayed separately and not subtracted from positive sales metrics.
- SQL must be run in PostgreSQL and the Power BI `.pbix` must be built and validated in Power BI Desktop before describing those parts as complete.
