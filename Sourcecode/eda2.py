import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

db = sqlite3.connect("data/mutual_fund.db")


def bar(name, title, query, ylabel="Rs crore"):
    d = pd.read_sql(query, db)
    plt.figure(figsize=(11, 6))
    plt.bar(d.iloc[:, 0].astype(str), d.iloc[:, 1])
    plt.xticks(rotation=60, ha="right")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.tight_layout()
    plt.savefig("reports/" + name)
    plt.close()


bar("04_category_inflows.png", "Net inflow by category",
    "SELECT category, SUM(net_inflow_crore) v FROM category_inflows GROUP BY category ORDER BY v DESC")
bar("05_state_wise.png", "Transaction amount by state",
    "SELECT state, SUM(amount_inr)/10000000.0 v FROM fact_transactions GROUP BY state ORDER BY v DESC")
bar("06_gender.png", "Transaction amount by gender",
    "SELECT gender, SUM(amount_inr)/10000000.0 v FROM fact_transactions GROUP BY gender")
bar("07_city_tier.png", "Transaction amount by city tier",
    "SELECT city_tier, SUM(amount_inr)/10000000.0 v FROM fact_transactions GROUP BY city_tier")
bar("08_aum.png", "Latest AUM by fund house",
    "SELECT fund_house, aum_crore FROM fact_aum WHERE date = (SELECT MAX(date) FROM fact_aum) ORDER BY aum_crore DESC")

d = pd.read_sql("SELECT std_dev_ann_pct, return_3yr_pct FROM scheme_performance", db)
plt.figure(figsize=(9, 6))
plt.scatter(d["std_dev_ann_pct"], d["return_3yr_pct"])
plt.xlabel("Risk (std dev %)")
plt.ylabel("3 year return %")
plt.title("Risk vs return")
plt.tight_layout()
plt.savefig("reports/09_risk_return.png")
plt.close()

db.close()
print("6 charts saved in reports folder")