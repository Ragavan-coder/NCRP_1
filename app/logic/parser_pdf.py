import pdfplumber
import re

def parse_pdf(path):
    records = []

    with pdfplumber.open(path) as pdf:
        text = pdf.pages[0].extract_text()

        def f(p):
            m = re.search(p, text)
            return m.group(1).strip() if m else ""

        records.append({
            "Complaint_ID": f(r"Acknowledgement Number\s*:\s*(\d+)"),
            "Complainant_Name": f(r"Name\s+([A-Za-z*]+)"),
            "District": f(r"District\s+(.*)"),
            "Cybercrime_Category": f(r"Category of complaint\s+(.*)"),
            "Total_Amount": f(r"Total Fraudulent Amount reported by complainant\s*:\s*([\d,\.]+)"),
            "Source_File": path
        })

    return records
