# Power BI DAX Measures

Create these measures in a table named `_Measures`.

## Validated Baseline

Based on the actual database:

| KPI | Validated result |
|---|---:|
| Total Revenue | 15,843,553.24 |
| Total Orders | 99,441 |
| Unique Customers | 96,096 |
| Average Order Value | 159.33 |
| Average Review Score | 4.09 |
| Late Delivery Percentage | 6.77% |
| Top category | `health_beauty`, 1,441,248.07 |

## Core Measures

```DAX
Total Revenue =
SUMX (
    order_items,
    order_items[price] + order_items[freight_value]
)
```

Definition: sum of item price and freight for every order-item row. The measure must not join reviews or payments.

```DAX
Total Orders =
DISTINCTCOUNT ( orders[order_id] )
```

```DAX
Unique Customers =
DISTINCTCOUNT ( customers[customer_unique_id] )
```

If the visual is on an orders fact:

```DAX
Unique Customers on Orders =
CALCULATE (
    DISTINCTCOUNT ( customers[customer_unique_id] ),
    orders
)
```

```DAX
Average Order Value =
DIVIDE ( [Total Revenue], [Total Orders], 0 )
```

```DAX
Average Review Score =
AVERAGE ( order_reviews[review_score] )
```

```DAX
Review Count =
DISTINCTCOUNT ( order_reviews[review_id] )
```

## Delivery Measures

Power Query or DAX should compare the delivered timestamp with the estimated timestamp. The DAX definitions below use only orders with both dates.

```DAX
Delivered Orders =
CALCULATE (
    [Total Orders],
    NOT ( ISBLANK ( orders[order_delivered_customer_date] ) ),
    NOT ( ISBLANK ( orders[order_estimated_delivery_date] ) )
)
```

```DAX
Late Delivery Orders =
CALCULATE (
    [Delivered Orders],
    FILTER (
        orders,
        orders[order_delivered_customer_date] >
            orders[order_estimated_delivery_date]
    )
)
```

```DAX
Late Delivery Percentage =
DIVIDE ( [Late Delivery Orders], [Delivered Orders], 0 )
```

Format the result as Percentage with two decimal places.

```DAX
On-Time Delivery Percentage =
1 - [Late Delivery Percentage]
```

Alternatively, this explicit definition is easier to audit:

```DAX
On-Time Delivery Orders =
CALCULATE (
    [Delivered Orders],
    FILTER (
        orders,
        orders[order_delivered_customer_date] <=
            orders[order_estimated_delivery_date]
    )
)

On-Time Delivery Percentage =
DIVIDE ( [On-Time Delivery Orders], [Delivered Orders], 0 )
```

```DAX
Average Delivery Days =
AVERAGEX (
    FILTER (
        orders,
        NOT ( ISBLANK ( orders[order_delivered_customer_date] ) )
            && NOT ( ISBLANK ( orders[order_purchase_timestamp] ) )
    ),
    1.0 *
        DATEDIFF (
            orders[order_purchase_timestamp],
            orders[order_delivered_customer_date],
            DAY
        )
)
```

## Time and Growth Measures

Create a continuous Date table before using these measures:

```DAX
Date =
CALENDAR (
    MINX ( orders, orders[order_purchase_date] ),
    MAXX ( orders, orders[order_purchase_date] )
)
```

Add `Date[Year]`, `Date[Month Number]`, `Date[Month]`, and `Date[Year Month]` columns. Mark `Date[Date]` as the date table and relate it to `orders[order_purchase_date]`.

```DAX
Monthly Revenue =
CALCULATE (
    [Total Revenue],
    DATESMTD ( 'Date'[Date] )
)
```

For a true calendar-month total rather than a month-to-date running total, use:

```DAX
Calendar Month Revenue =
CALCULATE (
    [Total Revenue],
    DATESINPERIOD (
        'Date'[Date],
        MAX ( 'Date'[Date] ),
        -1,
        MONTH
    )
)
```

```DAX
Previous Month Revenue =
CALCULATE (
    [Total Revenue],
    DATEADD ( 'Date'[Date], -1, MONTH )
)
```

```DAX
Revenue Growth =
DIVIDE (
    [Total Revenue] - [Previous Month Revenue],
    [Previous Month Revenue],
    0
)
```

## Category Measure

```DAX
Top Product Category =
VAR TopCategory =
    TOPN (
        1,
        VALUES (
            product_category_translation[product_category_name_english]
        ),
        [Total Revenue],
        DESC
    )
RETURN
    CONCATENATEX (
        TopCategory,
        product_category_translation[product_category_name_english],
        ", "
    )
```

```DAX
Top Category Revenue =
MAXX (
    TOPN (
        1,
        SUMMARIZE (
            product_category_translation,
            product_category_translation[product_category_name_english],
            "@Revenue", [Total Revenue]
        ),
        [@Revenue],
        DESC
    ),
    [@Revenue]
)
```

The current highest-revenue category is `health_beauty` at 1,441,248.07.

## Payment Measures

```DAX
Payment Value =
SUM ( order_payments[payment_value] )
```

```DAX
Payment Share =
DIVIDE (
    [Payment Value],
    CALCULATE (
        [Payment Value],
        REMOVEFILTERS ( order_payments[payment_type] )
    ),
    0
)
```
