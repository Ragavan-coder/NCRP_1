# app/logic/audit.py

from datetime import datetime
from pathlib import Path
import csv

AUDIT_FILE = Path("data/audit_log.csv")

def log_action(action, details=""):
    AUDIT_FILE.parent.mkdir(exist_ok=True)

    new_file = not AUDIT_FILE.exists()

    with open(AUDIT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["timestamp", "action", "details"])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            action,
            details
        ])
