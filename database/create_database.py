"""Create the SQLite database from cleaned Olist CSV files."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.data_import import import_csv_files


def main() -> None:
    database = PROJECT_ROOT / "database" / "olist.db"
    source = PROJECT_ROOT / "data" / "processed"
    imported = import_csv_files(database, source)
    print(f"Created {database}")
    print(f"Imported tables: {', '.join(imported) if imported else 'none'}")


if __name__ == "__main__":
    main()
