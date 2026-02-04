import pandas as pd
from app.logic.parser_pdf import parse_pdf
from app.logic.parser_excel import parse_excel
from app.logic.deduplicate import deduplicate
from app.logic.exporter import export_excel

def process_files(paths):
    rows = []

    for path in paths:
        if path.lower().endswith(".pdf"):
            rows.extend(parse_pdf(path))
        elif path.lower().endswith((".xlsx", ".csv")):
            rows.extend(parse_excel(path))

    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)
    df = deduplicate(df)
    export_excel(df)
    return df
