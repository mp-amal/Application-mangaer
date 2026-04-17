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
        return f"Within 7 days"
    if delta <= 15:
        return f"Within 15 days"
    if delta <= 30:
        return f"Within 30 days"
    return "Later"

def color_deadline_status(val):
    if val == "Within 7 days":
        return "background-color: #ffdddd; color: #b00020;"
    elif val == "Within 15 days":
        return "background-color: #fff4cc; color: #8a6d00;"
    elif val == "Within 30 days":
        return "background-color: #ddffdd; color: #0a6c2f;"
    return ""

def color_priority(val):
    if val == "High":
        # return "background-color: #ffd6d6; color: #a40000; font-weight: bold;"
        return "color: #a40000; font-weight: bold;"
    elif val == "Medium":
        return "color: #8a5a00;"
    elif val == "Low":
        return "color: #1e7e34;"
    return ""


def export_dataframe(df, export_dir, stem):
    export_dir = Path(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)

    csv_path = export_dir / f"{stem}.csv"
    xlsx_path = export_dir / f"{stem}.xlsx"

    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False)

    return csv_path, xlsx_path
