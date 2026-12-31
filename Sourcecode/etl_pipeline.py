import sqlite3
from pathlib import Path

import pandas as pd

db = sqlite3.connect("data/mutual_fund.db")

for file in sorted(Path("data/raw").glob("*.csv")):
    if file.name.startswith("live_nav"):
        continue
    df = pd.read_csv(file).drop_duplicates()
    df.to_sql(file.stem, db, if_exists="replace", index=False)
    print(file.stem, len(df), list(df.columns))
db.executescript(Path("schema.sql").read_text())
for t in ["dim_fund", "fact_nav", "fact_aum", "fact_sip", "fact_transactions"]:
    print(t, len(pd.read_sql("SELECT * FROM " + t, db)))
db.close()