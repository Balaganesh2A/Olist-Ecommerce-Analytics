"""Import CSV files into a SQLite database."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

import pandas as pd


TABLE_NAMES = {
    "olist_customers_dataset.csv": "customers",
    "olist_geolocation_dataset.csv": "geolocation",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
    "olist_orders_dataset.csv": "orders",
    "olist_products_dataset.csv": "products",
    "product_category_name_translation.csv": "product_category_translation",
    "olist_sellers_dataset.csv": "sellers",
}

SCHEMAS = {
    "customers": ("customer_id TEXT PRIMARY KEY", "customer_unique_id TEXT", "customer_zip_code_prefix TEXT", "customer_city TEXT", "customer_state TEXT"),
    "geolocation": ("geolocation_zip_code_prefix TEXT", "geolocation_lat REAL", "geolocation_lng REAL", "geolocation_city TEXT", "geolocation_state TEXT"),
    "order_items": ("order_id TEXT", "order_item_id INTEGER", "product_id TEXT", "seller_id TEXT", "shipping_limit_date TEXT", "price REAL", "freight_value REAL", "PRIMARY KEY (order_id, order_item_id)", "FOREIGN KEY (order_id) REFERENCES orders(order_id)", "FOREIGN KEY (product_id) REFERENCES products(product_id)", "FOREIGN KEY (seller_id) REFERENCES sellers(seller_id)"),
    "order_payments": ("order_id TEXT", "payment_sequential INTEGER", "payment_type TEXT", "payment_installments INTEGER", "payment_value REAL", "PRIMARY KEY (order_id, payment_sequential)", "FOREIGN KEY (order_id) REFERENCES orders(order_id)"),
    "order_reviews": ("review_id TEXT PRIMARY KEY", "order_id TEXT", "review_score INTEGER", "review_comment_title TEXT", "review_comment_message TEXT", "review_creation_date TEXT", "review_answer_timestamp TEXT", "FOREIGN KEY (order_id) REFERENCES orders(order_id)"),
    "orders": ("order_id TEXT PRIMARY KEY", "customer_id TEXT", "order_status TEXT", "order_purchase_timestamp TEXT", "order_approved_at TEXT", "order_delivered_carrier_date TEXT", "order_delivered_customer_date TEXT", "order_estimated_delivery_date TEXT", "FOREIGN KEY (customer_id) REFERENCES customers(customer_id)"),
    "products": ("product_id TEXT PRIMARY KEY", "product_category_name TEXT", "product_name_lenght REAL", "product_description_lenght REAL", "product_photos_qty REAL", "product_weight_g REAL", "product_length_cm REAL", "product_height_cm REAL", "product_width_cm REAL"),
    "product_category_translation": ("product_category_name TEXT PRIMARY KEY", "product_category_name_english TEXT"),
    "sellers": ("seller_id TEXT PRIMARY KEY", "seller_zip_code_prefix TEXT", "seller_city TEXT", "seller_state TEXT"),
}


def import_csv_files(database_path: Path, source_dir: Path) -> list[str]:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    imported = []
    with sqlite3.connect(database_path) as connection:
        connection.execute("PRAGMA foreign_keys = OFF")
        for table_name, columns in SCHEMAS.items():
            connection.execute(f'DROP TABLE IF EXISTS "{table_name}"')
            connection.execute(f'CREATE TABLE "{table_name}" ({", ".join(columns)})')
        load_order = [
            "olist_customers_dataset.csv",
            "olist_geolocation_dataset.csv",
            "olist_products_dataset.csv",
            "product_category_name_translation.csv",
            "olist_sellers_dataset.csv",
            "olist_orders_dataset.csv",
            "olist_order_items_dataset.csv",
            "olist_order_payments_dataset.csv",
            "olist_order_reviews_dataset.csv",
        ]
        for filename in load_order:
            csv_path = source_dir / filename
            if not csv_path.exists():
                continue
            table_name = TABLE_NAMES[filename]
            df = pd.read_csv(csv_path)
            df.to_sql(table_name, connection, if_exists="append", index=False)
            imported.append(table_name)
        connection.execute("PRAGMA foreign_keys = ON")
        connection.commit()
    return imported


def main() -> None:
    parser = argparse.ArgumentParser(description="Import Olist CSV files into SQLite")
    parser.add_argument("--database", default="database/olist.db")
    parser.add_argument("--source-dir", default="data/processed")
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[1]
    database = project_root / args.database
    source = project_root / args.source_dir
    if not source.exists():
        source.mkdir(parents=True, exist_ok=True)
    imported = import_csv_files(database, source)
    print(f"Imported tables: {', '.join(imported) if imported else 'none'}")


if __name__ == "__main__":
    main()
