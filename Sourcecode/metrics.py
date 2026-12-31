import sqlite3

import numpy as np
import pandas as pd

RF = 0.065  # assumed risk-free rate per year

db = sqlite3.connect("data/mutual_fund.db")
nav = pd.read_sql("SELECT * FROM fact_nav", db, parse_dates=["date"])
names = pd.read_sql("SELECT amfi_code, scheme_name FROM dim_fund", db).set_index("amfi_code")
bench = pd.read_sql("SELECT * FROM benchmark_indices", db, parse_dates=["date"])
db.close()

prices = nav.pivot_table(index="date", columns="amfi_code", values="nav").sort_index().ffill()
returns = prices.pct_change(fill_method=None)

is_nifty = bench["index_name"].str.upper().str.replace(r"[\s_]", "", regex=True) == "NIFTY50"
nifty = bench[is_nifty].set_index("date")["close_value"].sort_index().pct_change()


def cagr(p, years):
    start = p.index[-1] - pd.DateOffset(years=years)
    if p.index[0] > start + pd.Timedelta(days=7):
        return np.nan  # not enough history
    first = p[p.index >= start].iloc[0]
    return ((p.iloc[-1] / first) ** (1 / years) - 1) * 100


rows = []
for code in prices.columns:
    p = prices[code].dropna()
    r = returns[code].dropna()
    excess = r - RF / 252
    downside = np.sqrt((np.minimum(excess, 0) ** 2).mean())
    both = pd.concat([r, nifty], axis=1, join="inner").dropna()
    beta = both.iloc[:, 0].cov(both.iloc[:, 1]) / both.iloc[:, 1].var()
    alpha = (both.iloc[:, 0].mean() - RF / 252 - beta * (both.iloc[:, 1].mean() - RF / 252)) * 252 * 100
    jb = len(r) / 6 * (r.skew() * 2 + r.kurt() * 2 / 4)
    rows.append({
        "amfi_code": code,
        "scheme_name": names.loc[code, "scheme_name"],
        "sharpe": excess.mean() / r.std() * np.sqrt(252),
        "sortino": excess.mean() / downside * np.sqrt(252),
        "alpha_pct": alpha,
        "beta": beta,
        "cagr_1y_pct": cagr(p, 1),
        "cagr_3y_pct": cagr(p, 3),
        "var_95_daily_pct": r.quantile(0.05) * 100,
        "max_drawdown_pct": (p / p.cummax() - 1).min() * 100,
        "normal_p_value": np.exp(-jb / 2),
    })

m = pd.DataFrame(rows).round(4)
ranks = m.sort_values("sharpe", ascending=False)
ranks.insert(0, "rank", range(1, len(ranks) + 1))
ranks.to_csv("reports/fund_sharpe_ranks.csv", index=False)
m[["amfi_code", "scheme_name", "var_95_daily_pct", "max_drawdown_pct"]].to_csv(
    "reports/var_drawdown_summary.csv", index=False)
returns.corr().round(3).to_csv("reports/correlation.csv")

print(ranks[["rank", "scheme_name", "sharpe", "max_drawdown_pct"]].head(5).to_string(index=False))
print("Done: 3 CSV files saved in reports folder")