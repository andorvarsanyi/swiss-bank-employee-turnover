"""Key numbers are written to one JSON file; the README test reads them from there."""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[2] / "reports" / "results.json"


def save_results(section: str, values: dict) -> None:
    data = json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else {}
    data[section] = values
    PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
