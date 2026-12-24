import pandas as pd
import numpy as np

def summarize(data):
    df = pd.DataFrame(data)
    if df.empty:
        return {"total": 0, "completion_rate": 0.0,
                "country_counts": {}, "status_counts": {}, "monthly_counts": {}}
    status = df["application_status"].astype(str).str.strip().str.lower()
    dates = pd.to_datetime(df["application_date"], errors="coerce")
    monthly = dates.dt.to_period("M").astype(str).value_counts().sort_index()
    return {
        "total": int(len(df)),
        "completion_rate": float(np.mean(status == "completed") * 100),
        "country_counts": df["destination_country"].value_counts().to_dict(),
        "status_counts": df["application_status"].value_counts().to_dict(),
        "monthly_counts": monthly.to_dict(),
        "counselor_counts": df["counselor"].value_counts().to_dict()
    }
