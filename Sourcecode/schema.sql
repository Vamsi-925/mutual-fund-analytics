DROP TABLE IF EXISTS fact_nav;
DROP TABLE IF EXISTS fact_aum;
DROP TABLE IF EXISTS fact_sip;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS dim_fund;

CREATE TABLE dim_fund (
  amfi_code INTEGER PRIMARY KEY,
  fund_house TEXT, scheme_name TEXT, category TEXT,
  sub_category TEXT, plan TEXT, benchmark TEXT, risk_category TEXT
);
INSERT INTO dim_fund
SELECT amfi_code, fund_house, scheme_name, category,
       sub_category, plan, benchmark, risk_category
FROM fund_master;

CREATE TABLE fact_nav (amfi_code INTEGER, date TEXT, nav REAL);
INSERT INTO fact_nav SELECT amfi_code, date, nav FROM nav_history;

CREATE TABLE fact_aum (date TEXT, fund_house TEXT, aum_crore REAL, num_schemes INTEGER);
INSERT INTO fact_aum
SELECT date, fund_house, aum_crore, num_schemes FROM aum_by_fund_house;

CREATE TABLE fact_sip (month TEXT, sip_inflow_crore REAL, active_sip_accounts_crore REAL);
INSERT INTO fact_sip
SELECT month, sip_inflow_crore, active_sip_accounts_crore FROM monthly_sip_inflows;

CREATE TABLE fact_transactions (
  investor_id TEXT, transaction_date TEXT, amfi_code INTEGER,
  transaction_type TEXT, amount_inr REAL,
  state TEXT, city_tier TEXT, age_group TEXT, gender TEXT
);
INSERT INTO fact_transactions
SELECT investor_id, transaction_date, amfi_code, transaction_type,
       amount_inr, state, city_tier, age_group, gender
FROM investor_transactions; 