"""Собирает bank.db (SQLite) из файлов датасета Berka в папке data_raw."""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data_raw"
DB = ROOT / "bank.db"

DISTRICT_COLS = [
    "district_id", "district_name", "region", "population",
    "towns_under_500", "towns_500_1999", "towns_2000_9999", "towns_over_10000",
    "cities", "urban_ratio", "avg_salary", "unemployment_95", "unemployment_96",
    "entrepreneurs_per_1000", "crimes_95", "crimes_96",
]

def read(name):
    return pd.read_csv(RAW / f"{name}.asc", sep=";", na_values=["?"],
                       encoding="latin-1", low_memory=False)

def iso_date(col):
    # 930705 -> 1993-07-05: в таком виде даты удобно сравнивать в SQL
    s = col.astype(str).str.zfill(6)
    return "19" + s.str[:2] + "-" + s.str[2:4] + "-" + s.str[4:6]

if DB.exists():
    raise SystemExit("bank.db already exists")

loan, account, trans, district = map(read, ["loan", "account", "trans", "district"])
district.columns = DISTRICT_COLS
for t in (loan, account, trans):
    t["date"] = iso_date(t["date"])

con = sqlite3.connect(DB)
for name, t in [("loan", loan), ("account", account), ("district", district), ("trans", trans)]:
    t.to_sql(name, con, index=False, chunksize=50000)
con.execute("CREATE INDEX idx_trans_account ON trans(account_id, date)")
con.execute("CREATE INDEX idx_loan_account ON loan(account_id)")
con.commit()
con.close()
print("bank.db ready")
