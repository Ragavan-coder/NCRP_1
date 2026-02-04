import pandas as pd
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill

DATA_DIR = Path("data")
OUTPUT_FILE = DATA_DIR / "master_complaints.xlsx"


def export_excel(df):
    # Ensure data folder exists
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if OUTPUT_FILE.exists():
        old_df = pd.read_excel(OUTPUT_FILE)
        df = pd.concat([old_df, df]).drop_duplicates(
            subset=["Complaint_ID"]
        )

    df.to_excel(OUTPUT_FILE, index=False)

    beautify_excel(OUTPUT_FILE)


def beautify_excel(path):
    wb = load_workbook(path)
    ws = wb.active

    header_fill = PatternFill(
        start_color="D9E1F2",
        end_color="D9E1F2",
        fill_type="solid"
    )
    header_font = Font(bold=True)
    center_align = Alignment(horizontal="center", vertical="center")

    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter

        for cell in col:
            cell.alignment = center_align
            if cell.row == 1:
                cell.fill = header_fill
                cell.font = header_font

            if cell.value:
                max_len = max(max_len, len(str(cell.value)))

        ws.column_dimensions[col_letter].width = max_len + 4

    ws.freeze_panes = "A2"
    wb.save(path)
