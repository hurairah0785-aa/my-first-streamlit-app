from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

def create_charts(data, output_dir="output/charts"):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(data)
    if df.empty:
        return []
    paths = []
    for column, title, filename, ylabel in [
        ("destination_country", "Applications by Destination Country", "applications_by_country.png", "Applications"),
        ("application_status", "Applications by Status", "applications_by_status.png", "Applications")
    ]:
        counts = df[column].value_counts()
        fig, ax = plt.subplots(figsize=(8, 4.5))
        counts.plot(kind="bar", ax=ax)
        ax.set_title(title); ax.set_ylabel(ylabel); ax.set_xlabel("")
        ax.tick_params(axis="x", rotation=25)
        fig.tight_layout()
        path = out / filename; fig.savefig(path, dpi=160); plt.close(fig); paths.append(path)
    dates = pd.to_datetime(df["application_date"], errors="coerce").dropna()
    if not dates.empty:
        counts = dates.dt.to_period("M").astype(str).value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(8, 4.5))
        counts.plot(kind="line", marker="o", ax=ax)
        ax.set_title("Monthly Application Volume"); ax.set_ylabel("Applications"); ax.set_xlabel("Month")
        fig.tight_layout()
        path = out / "monthly_applications.png"; fig.savefig(path, dpi=160); plt.close(fig); paths.append(path)
    return paths
