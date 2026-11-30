# Power BI Dashboard Guide

## Recommended Connection Method

Use Folder for the cleaned processed CSV files:

1. Open Power BI Desktop.
2. Select **Get Data > Folder**.
3. Choose `data/processed/`.
4. Select **Combine & Transform** if prompted.
5. Remove Folder connector helper columns.
6. Rename each query:
   - `olist_customers_dataset` → `customers`
   - `olist_geolocation_dataset` → `geolocation`
   - `olist_order_items_dataset` → `order_items`
   - `olist_order_payments_dataset` → `order_payments`
   - `olist_order_reviews_dataset` → `order_reviews`
   - `olist_orders_dataset` → `orders`
   - `olist_products_dataset` → `products`
   - `product_category_name_translation` → `product_category_translation`
   - `olist_sellers_dataset` → `sellers`
   - `geolocation_lookup` → `geolocation_lookup`
7. Set ZIP-prefix columns to `Text`.
8. Build relationships exactly as documented in `data_model.md`.

SQLite alternative:

1. Install a 64-bit SQLite ODBC driver.
2. Create a User or System DSN pointing to `database/olist.db`.
3. In Power BI, select **Get Data > ODBC**.
4. Load the nine tables.
5. Apply the same data types and relationships.

## Executive Overview - Step-by-Step Build

### 1. Create the Page

1. Add a new report page named **Executive Overview**.
2. Set canvas to 16:9.
3. Add a consistent header: `Olist Ecommerce | Executive Overview`.
4. Add a right-side filter pane, or place a header slicer row.

### 2. Create the Data Table

Create `_Measures` and add at least:

- `[Total Revenue]`
- `[Total Orders]`
- `[Unique Customers]`
- `[Average Order Value]`
- `[Average Review Score]`
- `[Late Delivery Percentage]`
- `[Revenue Growth]`
- `[Top Product Category]`

### 3. Add KPI Cards

Create six cards in the top row:

| Visual | Fields |
|---|---|
| Card | `[Total Revenue]`; format as currency |
| Card | `[Total Orders]`; format with thousands separator |
| Card | `[Unique Customers]`; format with thousands separator |
| Card | `[Average Order Value]`; format as currency |
| Card | `[Average Review Score]`; format to two decimals |
| Card | `[Late Delivery Percentage]`; format as percentage |

### 4. Add Monthly Revenue

- Visual: Line chart
- Axis: `Date[Year Month]` or `Date[Date]`
- Values: `[Total Revenue]`
- Legend: none
- Trend: none
- Slicer: `Date[Year]` and `Date[Month]`
- Tooltip: `[Revenue Growth]`

### 5. Add Top Categories

- Visual: Clustered bar chart
- Axis: `product_category_translation[product_category_name_english]`
- Values: `[Total Revenue]`
- Filter: Top 10
- Sort: Descending by `[Total Revenue]`
- Tooltip: `[Total Orders]`

The validated highest-revenue category is `health_beauty` at 1,441,248.07.

### 6. Add State Revenue

- Visual: Filled map or clustered bar chart
- Location/Axis: `customers[customer_state]`
- Values: `[Total Revenue]`
- Filter: Top 10 states
- Slicer: `Date[Year Month]`

Use a bar chart if map visuals or geocoding credentials are unavailable.

### 7. Add Executive Footer

Add text boxes for:

- Validated total: 15,843,553.24
- Validated orders: 99,441
- Validated unique customers: 96,096
- Validated late-delivery percentage: 6.77%

These figures should not be hard-coded inside visuals. Use measures and refresh the report to verify them.

## Page 2 - Customer Analytics

| Visual | Fields and values |
|---|---|
| KPI card | `[Unique Customers]` |
| Card | Repeat customer count; define separately from order-count analysis |
| Clustered bar | Axis `customers[customer_state]`; values `[Unique Customers]` |
| Table | `customers[customer_unique_id]`, `[Total Orders]`, `[Total Revenue]` |
| Stacked column | Customer order-count segment |

Create the repeat-customer segment in DAX or Power Query using distinct order count per `customer_unique_id`. Do not create it by counting order-item rows.

Slicers:

- `Date[Year]`
- `Date[Month]`
- `customers[customer_state]`

## Page 3 - Delivery Performance

| Visual | Fields and values |
|---|---|
| Card | `[Late Delivery Percentage]` |
| Card | `[On-Time Delivery Percentage]` |
| Card | `[Delivered Orders]` |
| Card | `[Average Delivery Days]` |
| Clustered column | Axis `customers[customer_state]`; values `[Late Delivery Percentage]` |
| Stacked column | Axis `orders[order_status]`; values `[Late Delivery Orders]`, `[On-Time Delivery Orders]` |
| Scatter chart | X actual delivery days; Y late days; Details `orders[order_id]` |

Filters:

- Include only rows where delivered and estimated dates are populated.
- Slicers for `Date[Year]`, `Date[Month]`, `customers[customer_state]`, `orders[order_status]`.

## Page 4 - Payment Analytics

| Visual | Fields and values |
|---|---|
| KPI card | `[Payment Value]` |
| Clustered bar | Axis `order_payments[payment_type]`; value `[Payment Value]` |
| 100% stacked bar or donut | Legend `payment_type`; value `[Payment Share]` |
| Column chart | Axis `Date[Month]`; value `[Payment Value]` |
| Histogram/column chart | Axis `order_payments[payment_installments]`; value `[Payment Value]` |

Slicers:

- `order_payments[payment_type]`
- `order_payments[payment_installments]`
- `Date[Year]`
- `Date[Month]`

Do not use `[Payment Value]` in sales-revenue comparisons as an alternate revenue measure. Use `[Total Revenue]` from `order_items`.

## Page 5 - Customer Satisfaction

| Visual | Fields and values |
|---|---|
| KPI card | `[Average Review Score]` |
| Card | `[Review Count]` |
| Column chart | Axis `order_reviews[review_score]`; value `[Review Count]` |
| Clustered bar | Axis English category; values `[Average Review Score]` |
| Line chart | Axis `Date[Month]`; value `[Average Review Score]` |
| Table | Product/category, `[Review Count]`, `[Average Review Score]` |

Filters:

- Apply category filter only through `products` -> `order_items` -> `orders` -> `order_reviews`.
- Slicers for `Date[Year]`, `Date[Month]`, English category.
- Require at least 100 reviewed orders before using low/high category rankings.

## Formatting Standards

- 16:9 page size.
- Use dark blue-green title/header colors and neutral background.
- Format currency as two decimals.
- Format rates as percentages with two decimals.
- Format whole counts with thousands separators.
- Keep each slicer selection synchronized across the five pages where relevant.
- Hide technical ID columns and helper fields.

## Final Validation Checklist

Before declaring the dashboard complete:

- Total Revenue equals 15,843,553.24.
- Total Orders equals 99,441.
- Unique Customers equals 96,096.
- Average Order Value equals 159.33.
- Average Review Score equals 4.09.
- Late Delivery Percentage equals 6.77%.
- Health and beauty is the highest-revenue category.
- No relationship is many-to-many.
- Revenue does not change when unrelated review or payment rows are filtered.
