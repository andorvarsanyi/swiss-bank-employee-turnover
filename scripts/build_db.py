"""Build data/bank.duckdb from the raw CSV files, run the quality checks and export the Power BI tables."""
import os
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]


def build(db_path: Path | str = ROOT / "data" / "bank.duckdb") -> duckdb.DuckDBPyConnection:
    os.chdir(ROOT)                                  # the SQL files use paths relative to the repository
    if db_path != ":memory:":
        Path(db_path).unlink(missing_ok=True)
    con = duckdb.connect(str(db_path))
    for name in ("01_staging", "02_model", "03_data_quality", "04_export_powerbi"):
        con.execute((ROOT / "sql" / f"{name}.sql").read_text(encoding="utf-8"))
    return con


if __name__ == "__main__":
    con = build()
    checks = con.sql("SELECT status, rows_found, check_name FROM dq.check_results").fetchall()
    for status, rows, name in checks:
        print(f"{status:>5}  {rows:>5}  {name}")
    sys.exit(any(status == "FAIL" for status, *_ in checks))
