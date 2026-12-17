"""Fetch NAV history from mfapi.in and save each scheme as a raw CSV."""
from pathlib import Path

import pandas as pd
import requests

RAW = Path("data/raw")

# code: name given in the task sheet
SCHEMES = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip",
}


def fetch(code):
    response = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
    response.raise_for_status()
    payload = response.json()
    if not payload.get("data"):
        raise ValueError("no NAV data returned")

    df = pd.DataFrame(payload["data"])  # columns: date, nav
    df["scheme_code"] = code
    df["scheme_name"] = payload["meta"]["scheme_name"]
    return df


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for code, expected in SCHEMES.items():
        try:
            df = fetch(code)
        except (requests.RequestException, ValueError) as error:
            print(f"{code} FAILED: {error}")
            continue

        df.to_csv(RAW / f"live_nav_{code}.csv", index=False)
        print(f"{code} | task says: {expected}")
        print(f"       | API says:  {df['scheme_name'].iloc[0]} ({len(df)} rows)")


if __name__ == "__main__":
    main()
