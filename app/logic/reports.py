import pandas as pd
from pathlib import Path


def generate_report(df):
    """
    Safely generate summary report from NCRP parsed data
    """

    out = Path("data/reports/summary_report.xlsx")
    out.parent.mkdir(parents=True, exist_ok=True)

    # ✅ SAFE TOTAL AMOUNT CALCULATION
    if "Amount_Lost" in df.columns:
        total_amount = df["Amount_Lost"].fillna(0).astype(float).sum()
    else:
        total_amount = 0

    summary = {
        "Total Complaints": [len(df)],
        "Total Amount": [total_amount]
    }

    pd.DataFrame(summary).to_excel(out, index=False)
    return out
