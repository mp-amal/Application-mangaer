from datetime import date
from pathlib import Path
import pandas as pd


def rows_to_dataframe(rows):
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame([dict(r) for r in rows])


def classify_deadline(deadline_str):
    if not deadline_str:
        return "No deadline"
    try:
        deadline = date.fromisoformat(deadline_str)
    except ValueError:
        return "Invalid date"

    today = date.today()
    delta = (deadline - today).days
    if delta < 0:
        return "Overdue"
    if delta <= 7:
        return "Within 7 days"
    if delta <= 30:
        return "Within 30 days"
    return "Later"


def export_dataframe(df, export_dir, stem):
    export_dir = Path(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)

    csv_path = export_dir / f"{stem}.csv"
    xlsx_path = export_dir / f"{stem}.xlsx"

    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False)

    return csv_path, xlsx_path
