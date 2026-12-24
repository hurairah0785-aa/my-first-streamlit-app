import re
import pandas as pd

def clean_record(record):
    """Create a standardized copy; do not invent missing information."""
    cleaned = dict(record)
    for key, value in cleaned.items():
        if isinstance(value, str):
            cleaned[key] = re.sub(r"\s+", " ", value).strip()
    if cleaned.get("student_name"):
        cleaned["student_name"] = cleaned["student_name"].title()
    if cleaned.get("email"):
        cleaned["email"] = cleaned["email"].lower()
    if cleaned.get("application_status"):
        status = cleaned["application_status"].lower()
        cleaned["application_status"] = {
            "in progress": "In Progress", "pending": "Pending",
            "completed": "Completed", "rejected": "Rejected"
        }.get(status, cleaned["application_status"].title())
    if cleaned.get("application_date"):
        cleaned["application_date"] = pd.to_datetime(
            cleaned["application_date"], errors="coerce"
        ).strftime("%Y-%m-%d") if pd.notna(pd.to_datetime(cleaned["application_date"], errors="coerce")) else cleaned["application_date"]
    return cleaned
