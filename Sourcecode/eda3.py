import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

db = sqlite3.connect("data/mutual_fund.db")


def chart(name, title, query, kind="bar", ylabel=""):
    d = pd.read_sql(query, db)
    plt.figure(figsize=(11, 6))
    x = d.iloc[:, 0].astype(str)
    if kind == "line":
        plt.plot(x, d.iloc[:, 1])
        plt.xticks(range(0, len(x), max(1, len(x) // 12)), rotation=60)
    else:
        plt.bar(x, d.iloc[:, 1])
        plt.xticks(rotation=60, ha="right")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.tight_layout()
    plt.savefig("reports/" + name)
    plt.close()


chart("10_nifty50.png", "Nifty 50 trend",
      "SELECT date, close_value FROM benchmark_indices WHERE UPPER(REPLACE(REPLACE(index_name,' ',''),'_',''))='NIFTY50' ORDER BY date",
      "line", "Close value")
chart("11_folios.png", "Total folios (crore)",
      "SELECT month, total_folios_crore FROM industry_folio_count ORDER BY month", "line", "Crore")
chart("12_sectors.png", "Holdings value by sector",
      "SELECT sector, SUM(market_value_cr) v FROM portfolio_holdings GROUP BY sector ORDER BY v DESC", ylabel="Rs crore")
chart("13_txn_type.png", "Number of transactions by type",
      "SELECT transaction_type, COUNT(*) FROM fact_transactions GROUP BY transaction_type", ylabel="Count")
chart("14_sharpe.png", "Top 10 funds by Sharpe ratio",
      "SELECT scheme_name, sharpe_ratio FROM scheme_performance ORDER BY sharpe_ratio DESC LIMIT 10", ylabel="Sharpe")
chart("15_expense.png", "Average expense ratio by category",
      "SELECT category, AVG(expense_ratio_pct) FROM scheme_performance GROUP BY category", ylabel="%")

db.close()
print("6 charts saved in reports folder")