"""Generate business reports and presentation content from SQLite query results."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE = PROJECT_ROOT / "database" / "olist.db"


def table_names(connection: sqlite3.Connection) -> list[str]:
    return [row[0] for row in connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )]


def scalar(connection: sqlite3.Connection, sql: str, default=None):
    try:
        row = connection.execute(sql).fetchone()
        return row[0] if row else default
    except sqlite3.Error:
        return default


def rows(connection: sqlite3.Connection, sql: str) -> list[dict]:
    cursor = connection.execute(sql)
    columns = [description[0] for description in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def calculate_findings(connection: sqlite3.Connection) -> dict:
    tables = set(table_names(connection))
    required = {"orders", "customers", "order_items", "order_reviews"}
    if not required.issubset(tables):
        return {"status": "Data unavailable"}

    total_orders = scalar(connection, "SELECT COUNT(DISTINCT order_id) FROM orders", 0)
    if total_orders == 0:
        return {"status": "No data imported"}

    revenue = scalar(connection, """
        SELECT ROUND(SUM(price + freight_value), 2)
        FROM order_items
    """, 0)
    unique_customers = scalar(connection, """
        SELECT COUNT(DISTINCT c.customer_unique_id)
        FROM customers c
        JOIN orders o ON o.customer_id = c.customer_id
    """, 0)
    avg_review = scalar(connection, "SELECT ROUND(AVG(review_score), 2) FROM order_reviews")
    late = scalar(connection, """
        SELECT ROUND(100.0 * SUM(CASE WHEN date(order_delivered_customer_date) >
                                          date(order_estimated_delivery_date) THEN 1 ELSE 0 END)
                     / NULLIF(COUNT(*), 0), 2)
        FROM orders
        WHERE order_delivered_customer_date IS NOT NULL
          AND order_estimated_delivery_date IS NOT NULL
    """)
    monthly = rows(connection, """
        SELECT substr(o.order_purchase_timestamp, 1, 7) AS month,
               ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue
        FROM orders o JOIN order_items oi ON oi.order_id = o.order_id
        GROUP BY substr(o.order_purchase_timestamp, 1, 7)
        ORDER BY month
    """)
    categories = rows(connection, """
        SELECT COALESCE(t.product_category_name_english,
                        p.product_category_name, 'Unknown') AS category,
               ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        LEFT JOIN product_category_translation t
          ON t.product_category_name = p.product_category_name
        GROUP BY COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown')
        ORDER BY revenue DESC
        LIMIT 10
    """)
    avg_order_value = round((revenue or 0) / total_orders, 2)
    return {
        "status": "Complete",
        "total_orders": total_orders,
        "total_revenue": revenue,
        "average_order_value": avg_order_value,
        "unique_customers": unique_customers,
        "average_review_score": avg_review,
        "late_delivery_percentage": late,
        "monthly_revenue": monthly,
        "top_categories": categories,
    }


def write_business_report(findings: dict) -> None:
    path = PROJECT_ROOT / "reports" / "business_analysis_report.md"
    if findings["status"] != "Complete":
        lines = [
            "# Business Analysis Report",
            "",
            "## Status",
            "",
            "No Olist source CSV files have been imported. Business KPI and trend findings are unavailable.",
            "Place the nine expected CSV files in `data/raw/`, then run:",
            "",
            "```powershell",
            "python scripts/data_audit.py",
            "python scripts/data_cleaning.py",
            "python database/create_database.py",
            "python scripts/generate_reports.py",
            "```",
        ]
    else:
        top = findings["top_categories"][0] if findings["top_categories"] else None
        top_text = f"{top['category']} (`{top['revenue']}`)" if top else "Unavailable"
        lines = [
            "# Business Analysis Report",
            "",
            "## KPI Results",
            "",
            "| KPI | Definition | Result |",
            "|---|---|---:|",
            f"| Total orders | Distinct `order_id` values | {findings['total_orders']} |",
            f"| Total revenue | Sum of item price plus freight, joined once per order item | {findings['total_revenue']} |",
            f"| Average order value | Total revenue divided by distinct order count | {findings['average_order_value']} |",
            f"| Unique customers | Distinct `customer_unique_id` values | {findings['unique_customers']} |",
            f"| Average review score | Mean of `review_score` | {findings['average_review_score']} |",
            f"| Late delivery percentage | Delivered orders delivered after estimated date / delivered orders | {findings['late_delivery_percentage']} |",
            "",
            "## Monthly Revenue",
            "",
            "| Month | Revenue |",
            "|---|---:|",
        ]
        lines.extend([f"| {row['month']} | {row['revenue']} |" for row in findings["monthly_revenue"]])
        lines.extend([
            "",
            "## Top-Performing Categories",
            "",
            "| Rank | Category | Revenue |",
            "|---:|---|---:|",
        ])
        lines.extend([
            f"| {index} | {row['category']} | {row['revenue']} |"
            for index, row in enumerate(findings["top_categories"], start=1)
        ])
        lines.extend(["", "## Principal Finding", "", f"- The highest-revenue category in this dataset is {top_text}."])
    path.write_text("\n".join(lines), encoding="utf-8")


def write_recommendations(findings: dict) -> None:
    path = PROJECT_ROOT / "reports" / "recommendations.md"
    if findings["status"] != "Complete":
        text = """# Recommendations

No evidence-based recommendations can be finalized until the source CSV files are available.

1. Import all nine CSV files.
2. Resolve missing values and relationship gaps identified by the audit.
3. Re-run the SQL and reporting workflow.
4. Prioritize categories and states with weak delivery performance or satisfaction.
"""
    else:
        text = f"""# Recommendations

## Immediate Priorities

1. Protect the highest-revenue category by reviewing stock availability and delivery reliability.
2. Investigate the `{findings['late_delivery_percentage']}` late-delivery rate and prioritize the states with the worst on-time performance.
3. Use review-score analysis to target low-satisfaction categories and recurring service problems.
4. Segment repeat and one-time customers to improve retention without inflating the unique-customer KPI.

## Measurement Guardrails

- Count orders with `COUNT(DISTINCT order_id)`.
- Count unique customers with `COUNT(DISTINCT customer_unique_id)`.
- Aggregate item revenue only after ensuring each order is not duplicated through a customer or review join.
- Reconcile delivered-order metrics only against orders with both delivered and estimated dates.
"""
    path.write_text(text, encoding="utf-8")


def write_presentation(findings: dict) -> None:
    path = PROJECT_ROOT / "presentation" / "presentation_content.md"
    if findings["status"] != "Complete":
        slides = [
            "## Slide 1 - Project Title",
            "**Olist Ecommerce Analytics**",
            "",
            "## Slide 2 - Business Context",
            "- Data source: Brazilian Olist ecommerce datasets",
            "- Goal: Measure sales, customers, delivery, payment, and satisfaction",
            "- Status: Awaiting source CSV files",
            "",
            "## Slide 3 - Data and Method",
            "- Nine expected CSV files",
            "- SQLite analytical model",
            "- Python audit and cleaning",
            "- SQL KPI and trend queries",
            "",
            "## Slide 4 - KPI Status",
            "Results pending source import.",
            "",
            "## Slide 5 - Analysis Status",
            "Run the audit, cleaning, import, and report scripts after adding CSV files.",
            "",
            "## Slide 6 - Dashboard Plan",
            "Executive, Customer, Delivery, Payment, and Satisfaction pages.",
            "",
            "## Slide 7 - Next Actions",
            "Import data, validate relationships, rebuild findings, and publish a Power BI dashboard.",
        ]
    else:
        slides = [
            "## Slide 1 - Project Title",
            "**Olist Ecommerce Analytics**",
            "",
            "## Slide 2 - Executive Snapshot",
            f"- Total orders: {findings['total_orders']}",
            f"- Total revenue: {findings['total_revenue']}",
            f"- Unique customers: {findings['unique_customers']}",
            f"- Average review score: {findings['average_review_score']}",
            "",
            "## Slide 3 - Sales Performance",
            f"- Average order value: {findings['average_order_value']}",
            "- Revenue trend and top categories are detailed in the business report.",
            "",
            "## Slide 4 - Category Performance",
            "\n".join([f"- {row['category']}: {row['revenue']}" for row in findings["top_categories"][:5]]),
            "",
            "## Slide 5 - Delivery Performance",
            f"- Late delivery percentage: {findings['late_delivery_percentage']}%",
            "",
            "## Slide 6 - Dashboard Plan",
            "- Executive Overview, Customer Analytics, Delivery Performance, Payment Analytics, Customer Satisfaction",
            "",
            "## Slide 7 - Recommendations",
            "- Protect high-revenue categories",
            "- Improve late-delivery hotspots",
            "- Target low-satisfaction categories",
            "- Retain repeat customers",
        ]
    path.write_text("\n".join(slides), encoding="utf-8")


def execute_sql_files(connection: sqlite3.Connection) -> dict:
    results = {}
    for sql_path in sorted((PROJECT_ROOT / "sql").glob("*.sql")):
        statements = [part.strip() for part in sql_path.read_text(encoding="utf-8").split(";") if part.strip()]
        statement_results = []
        for statement in statements:
            try:
                cursor = connection.execute(statement)
                if cursor.description:
                    columns = [description[0] for description in cursor.description]
                    statement_results.append({
                        "columns": columns,
                        "rows": [dict(zip(columns, row)) for row in cursor.fetchall()],
                    })
            except sqlite3.Error as error:
                statement_results.append({"error": str(error)})
        results[sql_path.name] = statement_results
    return results


def main() -> None:
    with sqlite3.connect(DATABASE) as connection:
        findings = calculate_findings(connection)
        sql_results = execute_sql_files(connection)

    (PROJECT_ROOT / "reports" / "business_findings.json").write_text(
        json.dumps(findings, indent=2, default=str), encoding="utf-8"
    )
    (PROJECT_ROOT / "reports" / "sql_results.json").write_text(
        json.dumps(sql_results, indent=2, default=str), encoding="utf-8"
    )
    write_business_report(findings)
    write_recommendations(findings)
    write_presentation(findings)
    print(json.dumps(findings, indent=2, default=str))


if __name__ == "__main__":
    main()
