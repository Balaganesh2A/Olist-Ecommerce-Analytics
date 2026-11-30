# Power BI Data Model

## Verified Source Schema

| Table | Actual rows | Role | Primary key |
|---|---:|---|---|
| `orders` | 99,441 | Central order fact | `order_id` |
| `order_items` | 112,650 | Revenue fact; one row per order item | Composite: (`order_id`, `order_item_id`) |
| `order_payments` | 103,886 | Payment fact; one row per payment sequence | Composite: (`order_id`, `payment_sequential`) |
| `order_reviews` | 98,410 | Satisfaction fact; cleaned by `review_id` | `review_id` |
| `customers` | 99,441 | Customer dimension | `customer_id` |
| `products` | 32,951 | Product dimension | `product_id` |
| `sellers` | 3,095 | Seller dimension | `seller_id` |
| `product_category_translation` | 71 | Category dimension | `product_category_name` |
| `geolocation` | 738,332 processed rows | Geographic lookup | No source primary key; aggregate in Power Query |
| `geolocation_lookup.csv` | 19,015 | Unique geographic dimension | `geolocation_zip_code_prefix` |

The review fact contains 814 fewer rows than the raw file because duplicate `review_id` values were removed during cleaning. The geolocation fact contains 738,332 rows after exact duplicate rows were removed.

## Exact Relationships

Create these relationships in Model view:

| From | To | Cardinality | Filter direction |
|---|---|---|---|
| `customers[customer_id]` | `orders[customer_id]` | 1:* | Single: customers -> orders |
| `orders[order_id]` | `order_items[order_id]` | 1:* | Single: orders -> order_items |
| `products[product_id]` | `order_items[product_id]` | 1:* | Single: products -> order_items |
| `sellers[seller_id]` | `order_items[seller_id]` | 1:* | Single: sellers -> order_items |
| `orders[order_id]` | `order_payments[order_id]` | 1:* | Single: orders -> payments |
| `orders[order_id]` | `order_reviews[order_id]` | 1:* | Single: orders -> reviews |
| `product_category_translation[product_category_name]` | `products[product_category_name]` | 1:* | Single: translation -> products |
| `Date[Date]` | `orders[order_purchase_date]` | 1:* | Single: Date -> orders |

Do not connect `order_items`, `order_payments`, or `order_reviews` directly to one another.

## Geolocation Handling

Do not directly relate the raw geolocation table to `customers` or `orders` with ZIP code if the table contains multiple coordinate or city rows. In Power Query:

1. Load the prepared `geolocation_lookup.csv` containing 19,015 unique ZIP prefixes.
2. Set `geolocation_zip_code_prefix` as a text key.
3. Mark it as the primary key in Power BI.
4. Add a relationship `geolocation_lookup[geolocation_zip_code_prefix]` -> `customers[customer_zip_code_prefix]` as 1:*.
5. Filter direction must remain geography lookup -> customers.

Do not set ZIP-code relationships between geolocation and both customers and sellers, because that creates more ambiguous many-sided geography paths.

## Fact and Dimension Roles

**Fact tables**

- `order_items`: primary revenue fact.
- `order_payments`: payment fact.
- `order_reviews`: satisfaction fact.
- `orders`: order grain fact used for order, delivery, status, and customer counts.

**Dimension tables**

- `Date`
- `customers`
- `products`
- `product_category_translation`
- `sellers`
- `geolocation_lookup`

## Cardinality Guardrails

- `orders[order_id]` is unique in the verified source: 99,441 rows and 99,441 distinct IDs.
- `order_items[order_id]` repeats because multiple items may belong to an order. Never use `COUNTROWS(order_items)` for Total Orders.
- `order_payments[order_id]` repeats when an order has multiple payment records or installments.
- `order_reviews[order_id]` is not assumed unique. Use `review_id` for review count and `Average Review Score` directly on review rows.
- Revenue is calculated only from `order_items`, preventing review or payment row multiplication.
- `Total Orders` always uses `DISTINCTCOUNT(orders[order_id])`.

## Power Query Data Types

- Convert ZIP-prefix columns to `Text`.
- Convert `order_purchase_timestamp`, approval, carrier, delivered and estimated dates to `DateTime`.
- Add `order_purchase_date = Date.From([order_purchase_timestamp])`.
- Add `order_month = StartOfMonth([order_purchase_date])`.
- Convert review, item, payment and product numeric IDs to `Text` where appropriate.
- Convert `price`, `freight_value`, `payment_value` and review score to numeric types.
