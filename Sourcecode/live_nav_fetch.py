import glob
from pathlib import Path

import pandas as pd
import requests

RAW = Path("data/raw")


def load_schemes():
    path = glob.glob("data/*/*scheme_performance.csv", recursive=True)[0]
    df = pd.read_csv(path)
    code_col, name_col = df.columns[0], df.columns[1]
    return dict(zip(df[code_col], df[name_col]))


def fetch(code):
    response = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
    response.raise_for_status()
    payload = response.json()
    if not payload.get("data"):
        raise ValueError("no NAV data returned")

    df = pd.DataFrame(payload["data"])
    df["scheme_code"] = code
    df["scheme_name"] = payload["meta"]["scheme_name"]
    return df


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    schemes = load_schemes()
    ok = 0
    for code, expected in schemes.items():
        try:
            df = fetch(code)
        except (requests.RequestException, ValueError) as error:
            print(f"{code} FAILED: {error}")
            continue

        df.to_csv(RAW / f"live_nav_{code}.csv", index=False)
        ok += 1
        print(f"{code} | dataset: {expected}")
        print(f"       | API:     {df['scheme_name'].iloc[0]} ({len(df)} rows)")
    print(f"\nDone: {ok} of {len(schemes)} schemes fetched")


if __name__== "__main__":
    main()