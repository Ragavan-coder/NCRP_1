import csv
from datetime import datetime
from pathlib import Path

FILE = Path("data/uploaded_files.csv")

def log_uploaded(files):
    FILE.parent.mkdir(exist_ok=True)
    new = not FILE.exists()

    with open(FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["timestamp", "file_path"])
        for fpath in files:
            w.writerow([datetime.now(), fpath])
