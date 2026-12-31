import sqlite3
import pandas as pd

db = sqlite3.connect("data/mutual_fund.db")
perf = pd.read_sql("SELECT * FROM scheme_performance", db)
db.close()

appetite = input("Risk appetite (Low / Moderate / High): ").strip().lower()
match = perf[perf["risk_grade"].str.lower() == appetite]
if match.empty:
    print("No funds found. Type Low, Moderate or High.")
else:
    top = match.nlargest(3, "sharpe_ratio")
    print(top[["scheme_name", "risk_grade", "sharpe_ratio"]].to_string(index=False))
