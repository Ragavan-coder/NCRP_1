def deduplicate(df):
    return df.drop_duplicates(subset=["Complaint_ID"])
