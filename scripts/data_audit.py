"""Audit Olist CSV files without modifying the source datasets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


EXPECTED_FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "product_category_name_translation.csv",
    "olist_sellers_dataset.csv",
]


def audit_csv(path: Path) -> dict:
    df = pd.read_csv(path)
    return {
        "file": path.name,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": [
            {"name": str(c), "dtype": str(dtype)}
            for c, dtype in df.dtypes.items()
        ],
        "missing_values": {
            str(column): int(count)
            for column, count in df.isna().sum().items()
            if int(count) > 0
        },
        "duplicate_rows": int(df.duplicated().sum()),
    }


def write_markdown_report(results: dict, output_path: Path) -> None:
    lines = [
        "# Data Audit Report",
        "",
        "This report reflects the CSV files currently available in `data/raw/`.",
        "",
        "## Dataset Availability",
        "",
    ]

    missing = results["missing_files"]
    lines.append(f"- Present CSV files: **{len(results['audited_files'])}**")
    lines.append(f"- Missing expected files: **{len(missing)}**")
    if missing:
        for name in missing:
            lines.append(f"  - `{name}`")

    lines.extend(["", "## Dataset Summary", "", "| File | Rows | Columns | Duplicate Rows | Missing Cells |", "|---|---:|---:|---:|---:|"])
    for item in results["audits"]:
        missing_cells = sum(item["missing_values"].values())
        lines.append(
            f"| `{item['file']}` | {item['row_count']} | {item['column_count']} "
            f"| {item['duplicate_rows']} | {missing_cells} |"
        )

    for item in results["audits"]:
        lines.extend(["", f"### `{item['file']}`", "", "| Column | Data Type | Missing Values |", "|---|---|---:|"])
        missing_by_col = item["missing_values"]
        for column in item["columns"]:
            name = column["name"]
            lines.append(f"| `{name}` | `{column['dtype']}` | {missing_by_col.get(name, 0)} |")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")


def run_audit(raw_dir: Path, report_path: Path, json_path: Path) -> dict:
    audits = []
    present_names = set()
    for csv_path in sorted(raw_dir.glob("*.csv")):
        present_names.add(csv_path.name)
        audits.append(audit_csv(csv_path))

    results = {
        "expected_files": EXPECTED_FILES,
        "missing_files": [name for name in EXPECTED_FILES if name not in present_names],
        "audited_files": [item["file"] for item in audits],
        "audits": audits,
    }
    json_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    write_markdown_report(results, report_path)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit Olist CSV files")
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--report", default="reports/data_audit_report.md")
    parser.add_argument("--json", default="reports/data_audit.json")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    results = run_audit(project_root / args.raw_dir, project_root / args.report, project_root / args.json)
    print(json.dumps({
        "audited_files": results["audited_files"],
        "missing_files": results["missing_files"],
    }, indent=2))


if __name__ == "__main__":
    main()
