import re
from datetime import datetime

REQUIRED = ["student_name", "email", "phone", "destination_country",
            "university", "course", "application_status", "application_date"]
VALID_STATUSES = {"pending", "in progress", "completed", "rejected"}

def validate_record(record):
    """Return a list of validation issues; an empty list means accepted."""
    issues = []
    for field in REQUIRED:
        if not str(record.get(field, "")).strip():
            issues.append(f"Missing required field: {field}")
    email = str(record.get("email", "")).strip()
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        issues.append("Invalid email format")
    phone = re.sub(r"[\s\-()]", "", str(record.get("phone", "")))
    if phone and not re.fullmatch(r"\+?\d{7,15}", phone):
        issues.append("Invalid phone format")
    status = str(record.get("application_status", "")).strip().lower()
    if status and status not in VALID_STATUSES:
        issues.append("Unrecognized application status")
    try:
        datetime.strptime(str(record.get("application_date", "")).strip(), "%Y-%m-%d")
    except ValueError:
        if str(record.get("application_date", "")).strip():
            issues.append("Application date must use YYYY-MM-DD")
    return issues
