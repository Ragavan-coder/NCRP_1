import pandas as pd

def parse_excel(path):
    df = pd.read_csv(path) if path.endswith(".csv") else pd.read_excel(path)
    df.columns = [c.strip().replace(" ", "_") for c in df.columns]
    df["Source_File"] = path
    return df.to_dict("records")
