from app.logic.parser_pdf import parse_ncrp_pdf
from app.logic.parser_excel import parse_excel_or_csv

def route_file(file_path):
    if file_path.lower().endswith(".pdf"):
        return parse_ncrp_pdf(file_path)
    elif file_path.lower().endswith((".xlsx", ".csv")):
        return parse_excel_or_csv(file_path)
    return []
