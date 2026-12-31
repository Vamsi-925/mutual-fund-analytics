"""Load the provided CSVs, explore the fund master and validate AMFI codes."""
from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
REPORT = Path("reports/data_quality_summary.txt")

# Change these if your CSV column names are different
CODE_COL = "amfi_code"
EXPLORE_COLS = ["fund_house", "category", "sub_category", "risk_grade"]


def load_all():
    """Read every provided CSV and print its basic details."""
    datasets = {}
    for path in sorted(RAW.glob("*.csv")):
        if path.name.startswith("live_nav_"):
            continue  # fetched files, not part of the provided datasets
        df = pd.read_csv(path)
        datasets[path.stem] = df
        print(f"\n===== {path.name} =====")
        print("Shape:", df.shape)
        print(df.dtypes)
        print(df.head())
    return datasets


def quality_notes(datasets):
    """Count missing values and duplicate rows in each dataset."""
    return [
        f"{name}: {len(df)} rows, {int(df.isna().sum().sum())} missing values, "
        f"{int(df.duplicated().sum())} duplicate rows"
        for name, df in datasets.items()
    ]


def explore_master(master):
    for col in EXPLORE_COLS:
        if col in master.columns:
            values = master[col].dropna().unique()
            print(f"\n{col} ({len(values)} unique):", values)
        else:
            print(f"\nColumn '{col}' not found. Available: {list(master.columns)}")


def validate_codes(master, history):
    """Return fund master codes that are absent from NAV history."""
    for df in (master, history):
        if CODE_COL not in df.columns:
            raise SystemExit(f"Set CODE_COL. Available: {list(df.columns)}")
    master_codes = set(master[CODE_COL].dropna().astype(int))
    history_codes = set(history[CODE_COL].dropna().astype(int))
    return sorted(master_codes - history_codes), len(master_codes)


def main():
    datasets = load_all()
    for required in ("fund_master", "nav_history"):
        if required not in datasets:
            raise SystemExit(f"{required}.csv not found. Loaded: {list(datasets)}")

    master = datasets["fund_master"]
    explore_master(master)
    missing, total = validate_codes(master, datasets["nav_history"])

    lines = ["DATA QUALITY SUMMARY", f"Datasets loaded: {len(datasets)}"]
    lines += quality_notes(datasets)
    lines.append(f"AMFI codes checked: {total}, missing from nav_history: {len(missing)}")
    if missing:
        lines.append(f"Missing codes: {missing}")

    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines))
    print("\n" + "\n".join(lines))


if __name__ == "__main__":
    main()
