"""Create cleaned analytical copies while preserving raw CSV files."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


DATE_COLUMNS = {
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "shipping_limit_date",
    "review_creation_date",
    "review_answer_timestamp",
}


PRIMARY_KEYS = {
    "olist_customers_dataset.csv": "customer_id",
    "olist_orders_dataset.csv": "order_id",
    "olist_order_items_dataset.csv": ["order_id", "order_item_id"],
    "olist_order_payments_dataset.csv": ["order_id", "payment_sequential"],
    "olist_order_reviews_dataset.csv": "review_id",
    "olist_products_dataset.csv": "product_id",
    "olist_sellers_dataset.csv": "seller_id",
    "product_category_name_translation.csv": "product_category_name",
}


def clean_csv(path: Path) -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(path)
    original_rows = len(df)
    df.columns = [str(column).strip() for column in df.columns]
    df = df.replace(r"^\s*$", pd.NA, regex=True)

    for column in df.columns:
        if column in DATE_COLUMNS:
            df[column] = pd.to_datetime(df[column], errors="coerce")

    key = PRIMARY_KEYS.get(path.name)
    duplicate_keys = 0
    if key:
        key_columns = key if isinstance(key, list) else [key]
        if all(column in df.columns for column in key_columns):
            duplicate_keys = int(df.duplicated(subset=key_columns).sum())

    duplicate_rows = int(df.duplicated().sum())
    df = df.drop_duplicates()

    if key:
        key_columns = key if isinstance(key, list) else [key]
        if all(column in df.columns for column in key_columns):
            df = df.drop_duplicates(subset=key_columns, keep="first")

    return df, {
        "file": path.name,
        "original_rows": original_rows,
        "cleaned_rows": len(df),
        "exact_duplicate_rows_removed": duplicate_rows,
        "duplicate_primary_key_rows_removed": duplicate_keys,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean Olist CSV files into processed data")
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--processed-dir", default="data/processed")
    parser.add_argument("--report", default="reports/data_cleaning_report.md")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    raw_dir = project_root / args.raw_dir
    processed_dir = project_root / args.processed_dir
    report_path = project_root / args.report
    processed_dir.mkdir(parents=True, exist_ok=True)

    summaries = []
    for csv_path in sorted(raw_dir.glob("*.csv")):
        cleaned, summary = clean_csv(csv_path)
        cleaned.to_csv(processed_dir / csv_path.name, index=False)
        summaries.append(summary)

    lines = [
        "# Data Cleaning Report",
        "",
        "Cleaning applies only to copies in `data/processed/`; `data/raw/` remains unchanged.",
        "",
        "| File | Original Rows | Cleaned Rows | Exact Duplicate Rows Removed | Duplicate Key Rows Removed |",
        "|---|---:|---:|---:|---:|",
    ]
    for item in summaries:
        lines.append(
            f"| `{item['file']}` | {item['original_rows']} | {item['cleaned_rows']} "
            f"| {item['exact_duplicate_rows_removed']} | {item['duplicate_primary_key_rows_removed']} |"
        )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Cleaned {len(summaries)} CSV files")


if __name__ == "__main__":
    main()
