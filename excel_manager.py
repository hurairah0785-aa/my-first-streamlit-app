from pathlib import Path
import pandas as pd
from openpyxl import load_workbook

SHEETS = ["Original_Data", "Cleaned_Data", "Rejected_Data", "Cleaning_Log"]

def save_workbook(original, cleaned, rejected, log, path="output/EdX_Student_Data.xlsx"):
    """Write the four workbook sheets. Keep a backup before replacing an existing file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = {
        "Original_Data": pd.DataFrame(original),
        "Cleaned_Data": pd.DataFrame(cleaned),
        "Rejected_Data": pd.DataFrame(rejected),
        "Cleaning_Log": pd.DataFrame(log)
    }
    mode = "a" if path.exists() else "w"
    with pd.ExcelWriter(path, engine="openpyxl", mode=mode,
                        if_sheet_exists="replace" if mode == "a" else None) as writer:
        for sheet, frame in frames.items():
            frame.to_excel(writer, sheet_name=sheet, index=False)
    return path
