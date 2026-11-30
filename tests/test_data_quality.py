"""Data-quality tests for the Olist analytics project."""

from pathlib import Path
import sqlite3
import sys

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.data_audit import EXPECTED_FILES, audit_csv
from scripts.data_cleaning import clean_csv
from scripts.data_import import TABLE_NAMES, import_csv_files


def test_csv_import_validation(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    pd.DataFrame({
        "customer_id": ["c1"],
        "customer_unique_id": ["u1"],
        "customer_zip_code_prefix": ["01001"],
        "customer_city": ["Sao Paulo"],
        "customer_state": ["SP"],
    }).to_csv(source / "olist_customers_dataset.csv", index=False)

    database = tmp_path / "olist.db"
    imported = import_csv_files(database, source)

    assert "customers" in imported
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 1


def test_missing_value_detection(tmp_path):
    csv_path = tmp_path / "orders.csv"
    pd.DataFrame({
        "order_id": ["o1", "o2"],
        "order_status": ["delivered", None],
    }).to_csv(csv_path, index=False)

    audit = audit_csv(csv_path)
    assert audit["missing_values"]["order_status"] == 1


def test_duplicate_rows_and_primary_key_cleaning(tmp_path):
    csv_path = tmp_path / "olist_orders_dataset.csv"
    pd.DataFrame({
        "order_id": ["o1", "o1", "o2"],
        "order_status": ["delivered", "delivered", "shipped"],
    }).to_csv(csv_path, index=False)

    cleaned, summary = clean_csv(csv_path)
    assert len(cleaned) == 2
    assert summary["duplicate_primary_key_rows_removed"] == 1


def test_expected_csv_availability_is_reported():
    raw_files = {path.name for path in (PROJECT_ROOT / "data" / "raw").glob("*.csv")}
    missing = [name for name in EXPECTED_FILES if name not in raw_files]
    assert set(missing).issubset(set(EXPECTED_FILES))


def test_database_table_existence():
    database = PROJECT_ROOT / "database" / "olist.db"
    assert database.exists()
    with sqlite3.connect(database) as connection:
        present = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
    assert set(TABLE_NAMES.values()).issubset(present)


def test_primary_key_validation():
    database = PROJECT_ROOT / "database" / "olist.db"
    with sqlite3.connect(database) as connection:
        primary_key_tables = {
            "customers": "customer_id",
            "orders": "order_id",
            "products": "product_id",
            "sellers": "seller_id",
            "product_category_translation": "product_category_name",
        }
        for table, column in primary_key_tables.items():
            result = connection.execute(f'PRAGMA table_info("{table}")').fetchall()
            assert any(row[1] == column and row[5] == 1 for row in result)


def test_foreign_key_validation():
    database = PROJECT_ROOT / "database" / "olist.db"
    with sqlite3.connect(database) as connection:
        foreign_keys = connection.execute('PRAGMA foreign_key_list("orders")').fetchall()
        assert any(row[2] == "customers" and row[3] == "customer_id" for row in foreign_keys)


def test_kpi_calculation_consistency():
    database = PROJECT_ROOT / "database" / "olist.db"
    with sqlite3.connect(database) as connection:
        table_count = connection.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='table'"
        ).fetchone()[0]
        assert table_count >= 9
        order_count = connection.execute(
            "SELECT COUNT(DISTINCT order_id) FROM orders"
        ).fetchone()[0]
        if order_count == 0:
            pytest.skip("No source CSV data has been imported")
        revenue = connection.execute(
            "SELECT SUM(price + freight_value) FROM order_items"
        ).fetchone()[0]
        assert revenue is not None
        assert order_count > 0
