# Recommendations

## Immediate Priorities

1. Protect the highest-revenue category by reviewing stock availability and delivery reliability.
2. Investigate the `6.77` late-delivery rate and prioritize the states with the worst on-time performance.
3. Use review-score analysis to target low-satisfaction categories and recurring service problems.
4. Segment repeat and one-time customers to improve retention without inflating the unique-customer KPI.

## Measurement Guardrails

- Count orders with `COUNT(DISTINCT order_id)`.
- Count unique customers with `COUNT(DISTINCT customer_unique_id)`.
- Aggregate item revenue only after ensuring each order is not duplicated through a customer or review join.
- Reconcile delivered-order metrics only against orders with both delivered and estimated dates.
