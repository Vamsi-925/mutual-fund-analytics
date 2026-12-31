import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

db = sqlite3.connect("data/mutual_fund.db")
Path("reports").mkdir(exist_ok=True)


def save(name, title):
    plt.title(title)
    plt.tight_layout()
    plt.savefig("reports/" + name)
    plt.close()


nav = pd.read_sql("SELECT * FROM fact_nav", db, parse_dates=["date"])
names = pd.read_sql("SELECT amfi_code, scheme_name FROM dim_fund", db)
plt.figure(figsize=(12, 6))
for code, name in names.head(5).values:
    d = nav[nav["amfi_code"] == code].sort_values("date")
    plt.plot(d["date"], d["nav"], label=name)
plt.ylabel("NAV (Rs)")
plt.legend(fontsize=8)
save("01_nav_trend.png", "NAV trend of 5 funds")

sip = pd.read_sql("SELECT * FROM fact_sip ORDER BY month", db)
plt.figure(figsize=(12, 5))
plt.bar(sip["month"].astype(str), sip["sip_inflow_crore"])
plt.xticks(rotation=90)
plt.ylabel("Rs crore")
save("02_sip_inflows.png", "Monthly SIP inflows")

age = pd.read_sql("""SELECT age_group, SUM(amount_inr) / 10000000.0 AS crore
                     FROM fact_transactions GROUP BY age_group""", db)
plt.figure(figsize=(8, 5))
plt.bar(age["age_group"].astype(str), age["crore"])
plt.ylabel("Rs crore")
save("03_age_group.png", "Transaction amount by age group")

db.close()
print("3 charts saved in reports folder")