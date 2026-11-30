# Olist Brazilian E-Commerce Analytics

An end-to-end analytics portfolio project using the Olist Brazilian E-Commerce Public Dataset. The project audits and prepares the source CSVs, loads cleaned data into SQLite, analyzes marketplace performance with SQL and Python, and presents the results in a five-page Power BI report.

## 1. Project Overview

The project explores sales, customer behavior, products, payments, delivery performance, and customer reviews across the Olist marketplace. Its Python and SQL pipeline produces auditable outputs for the Power BI dashboard and business recommendations.

## 2. Business Problem and Objectives

Marketplace teams need a consistent view of revenue and order performance alongside customer, delivery, payment, and satisfaction indicators. This project aims to:

- Validate source-file completeness, data types, duplicates, and key relationships.
- Clean working copies without changing the original CSVs.
- Store the prepared data in SQLite and analyze it with reusable SQL.
- Define KPIs at the correct grain to avoid duplicate counting across fact tables.
- Present the results in an interactive Power BI report.

## 3. Dataset Description

The input is the nine-table Olist Brazilian E-Commerce dataset. Put the original CSV files in `data/raw/`; raw data is excluded from Git. The cleaning report records these input and processed row counts:

| Dataset | Rows in processed output | Description |
|---|---:|---|
| `olist_customers_dataset.csv` | 99,441 | Customer IDs and location |
| `olist_geolocation_dataset.csv` | 738,332 | ZIP-prefix geographic records after exact-duplicate removal |
| `olist_order_items_dataset.csv` | 112,650 | Items, prices, freight, products, and sellers per order |
| `olist_order_payments_dataset.csv` | 103,886 | Payment type, value, and installments |
| `olist_order_reviews_dataset.csv` | 98,410 | Review scores and comments; duplicate review IDs removed |
| `olist_orders_dataset.csv` | 99,441 | Order status and purchase/delivery dates |
| `olist_products_dataset.csv` | 32,951 | Product attributes and category keys |
| `product_category_name_translation.csv` | 71 | Portuguese-to-English category names |
| `olist_sellers_dataset.csv` | 3,095 | Seller IDs and location |

`geolocation_lookup.csv` is also prepared for Power BI and contains 19,015 unique ZIP prefixes.

## 4. Tools and Technologies

| Tool | Use |
|---|---|
| Python and pandas | Auditing, cleaning, imports, and report generation |
| SQLite | Local relational database |
| SQL | Data validation and business analysis |
| pytest | Data-quality and database tests |
| Power BI Desktop and DAX | Interactive dashboard and KPI measures |
| Excel | Optional manual review of exported tables; no Excel workbook is required by the pipeline |

## 5. Data Cleaning and Preparation

The cleaning workflow writes prepared copies to `data/processed/` and preserves `data/raw/`.

- The geolocation CSV was reduced from 1,000,163 to 738,332 rows by removing 261,831 exact duplicate rows.
- The reviews CSV was reduced from 99,224 to 98,410 rows by removing 814 duplicate `review_id` keys.
- The other seven processed datasets have the same row counts as their source files.
- The audit and cleaning reports document missing values, duplicates, data types, and validation details.

Run the audit and cleaning scripts again after replacing or updating the raw input files.

## 6. Database Design and Data Model

The SQLite database is `database/olist.db`. The documented model separates order, item, payment, and review facts; do not directly join those fact tables to one another for aggregate KPIs.

| Table | Role | Key |
|---|---|---|
| `orders` | Order-grain fact | `order_id` |
| `order_items` | Item/revenue fact | (`order_id`, `order_item_id`) |
| `order_payments` | Payment fact | (`order_id`, `payment_sequential`) |
| `order_reviews` | Review fact | `review_id` |
| `customers` | Customer dimension | `customer_id` |
| `products` | Product dimension | `product_id` |
| `sellers` | Seller dimension | `seller_id` |
| `product_category_translation` | Category dimension | `product_category_name` |
| `geolocation_lookup` | Prepared geography dimension | `geolocation_zip_code_prefix` |

The documented relationships are one-to-many and single-direction from dimensions to facts, including `customers → orders`, `orders → order_items`, `products → order_items`, `orders → order_payments`, and `orders → order_reviews`. See [`dashboard/data_model.md`](dashboard/data_model.md) for the full relationship and data-type specification.

**Model caveat:** the documented single-direction relationships do not provide a working product-category-to-review filter path through `products → order_items → orders → order_reviews`. Validate the loaded PBIX relationships and the category-review measure before interpreting category review charts; the documentation alone does not establish the actual loaded model configuration.

## 7. Power BI Dashboard Pages

The report is organized into five pages:

1. **Executive Overview** — headline KPIs, monthly revenue, leading categories, and state performance.
2. **Customer Analytics** — customer counts and customer behavior by location and segment.
3. **Delivery Performance** — delivery timeliness and performance by state and order status.
4. **Payment Analytics** — payment types, payment values, and installment patterns.
5. **Customer Satisfaction** — review scores and review trends.

The saved Power BI report files are in `dashboard/`. The page designs, measures, and implementation guidance are documented in the [`dashboard guide`](dashboard/dashboard_guide.md).

## 8. Key Performance Indicators

The following values are from the project’s business-analysis report and SQL results. Revenue is calculated at order-item grain as item price plus freight, without joining reviews or payments.

| KPI | Definition | Reported result |
|---|---|---:|
| Total revenue | Sum of `price + freight_value` across order items | 15,843,553.24 |
| Total orders | Distinct `order_id` values | 99,441 |
| Unique customers | Distinct `customer_unique_id` values | 96,096 |
| Average order value | Total revenue divided by distinct orders | 159.33 |
| Average review score | Mean of `review_score` | 4.09 |
| Late delivery | Delivered orders after estimated delivery date, divided by delivered orders with both dates | 6.77% |

**Delivery KPI reconciliation:** the SQL baseline compares calendar dates and reports 6.77%. The DAX specification compares full timestamps; on the current database, that timestamp comparison yields 8.11% because deliveries later in the day on the estimated date are counted as late. The Executive Overview screenshot shows 8.11%. Align the measure to the intended date-level business definition before treating the dashboard card as validated.

## 9. Key Business Insights

- `health_beauty` is the highest-revenue category in the SQL report, with 1,441,248.07 in item price plus freight.
- November 2017 is the highest-revenue month in the reported monthly series, at 1,179,143.77.
- September 2018 is the final month in that series and has 166.46 in reported revenue. This is an observed value, not evidence of a confirmed demand collapse; check source-data coverage and period completeness before drawing a trend conclusion.
- The reported average review score is 4.09. Category-level review comparisons should be treated cautiously until the product-to-review filter path is verified.
- The reported late-delivery KPI is sensitive to whether the comparison uses calendar dates or full timestamps, as described above.

The detailed values are in [`reports/business_analysis_report.md`](reports/business_analysis_report.md) and [`reports/sql_results.json`](reports/sql_results.json).

## 10. Dashboard Screenshots

These are the existing dashboard page captures in `dashboard/screenshots/`.

### Executive Overview

![Executive Overview dashboard](dashboard/screenshots/executive_overview.png)

### Customer Analytics

![Customer Analytics dashboard](dashboard/screenshots/customer_analytics.png)

### Delivery Performance

![Delivery Performance dashboard](dashboard/screenshots/delivery_performance.png)

### Payment Analytics

![Payment Analytics dashboard](dashboard/screenshots/payment_analytics.png)

### Customer Satisfaction

![Customer Satisfaction dashboard](dashboard/screenshots/customer_satisfaction.png)

## 11. Project Folder Structure

```text
Olist-Ecommerce-Analytics/
├── data/
│   ├── raw/                         # Original CSVs; excluded from Git
│   └── processed/                   # Cleaned CSVs and geolocation lookup
├── database/
│   ├── create_database.py
│   └── olist.db
├── sql/                             # Seven validation and analysis queries
├── scripts/
│   ├── data_audit.py
│   ├── data_cleaning.py
│   ├── data_import.py
│   └── generate_reports.py
├── reports/                         # Audit, cleaning, analysis, findings, SQL output
├── dashboard/
│   ├── data_model.md
│   ├── dax_measures.md
│   ├── dashboard_guide.md
│   └── screenshots/                 # Five dashboard PNGs
├── presentation/
│   └── presentation_content.md
├── tests/
│   └── test_data_quality.py
├── requirements.txt
└── README.md
```

## 12. How to Run the Project

Use Python 3.10 or newer. Ensure the nine source CSVs are in `data/raw/`, then run these commands from the project root in PowerShell:

```powershell
python -m pip install -r requirements.txt
python scripts/data_audit.py
python scripts/data_cleaning.py
python database/create_database.py
python scripts/generate_reports.py
pytest -q
```

The scripts create the processed files, SQLite database, SQL result JSON, and Markdown reports. Raw CSVs are not modified. To build or refresh the Power BI report, use the prepared data and follow [`dashboard/dashboard_guide.md`](dashboard/dashboard_guide.md), then validate the relationships and KPI values in Power BI Desktop.

## 13. Business Recommendations

- Protect the leading `health_beauty` category by monitoring its stock availability and delivery reliability.
- Investigate late-delivery performance by state and prioritize the highest-rate regions in the SQL results.
- Use review analysis to identify satisfaction problems, while validating the category-to-review filter path first.
- Segment repeat and one-time customers using distinct orders per `customer_unique_id`; avoid counting item rows as customer orders.
- Reconcile delivery-date definitions across SQL and DAX so reported operational KPIs use the same rule.

These recommendations follow the project’s [`reports/recommendations.md`](reports/recommendations.md) and validated analysis outputs.

## 14. Limitations

- Raw source CSVs are not included in Git; users must provide them locally.
- Monthly values at the edge of the source period may represent incomplete periods. September 2018 should not be treated as a full-month comparison without checking coverage.
- The late-delivery percentage differs when calculated using calendar dates versus full timestamps; standardize the definition before comparing dashboard and SQL results.
- Category review analysis depends on a filter path that is not supported by the documented single-direction relationships without an additional modeling or measure solution.

## 15. Author

**[Your Name]** — Data Analyst Portfolio Project
