"""Проверяет данные, сохраняет таблицу для Power BI и рисует графики.

Запуск: python analysis.py  (сначала должен быть создан bank.db)
"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

# 1. Создаём итоговую таблицу тем же SQL, что и в DBeaver, и забираем её в pandas
con = sqlite3.connect(ROOT / "bank.db")
con.executescript((ROOT / "sql" / "02_loan_features.sql").read_text(encoding="utf-8"))
df = pd.read_sql("SELECT * FROM loan_features", con)
con.close()

# 2. Проверки: если что-то не сойдётся, скрипт остановится с ошибкой
assert len(df) == 682, "должно быть 682 кредита"
assert df["loan_id"].is_unique, "кредиты не должны повторяться"
assert df["is_bad"].sum() == 76, "должно быть 76 проблемных"
assert df["min_balance_before"].notna().all(), "у каждого кредита должна быть история счёта"
print("Проверки пройдены\n")

# 3. Делим кредиты на группы
def risk_group(row):
    if row["was_negative"] == 1:
        return "Был минус на счёте"
    if row["payments"] >= 6000:
        return "Без минуса, платёж 6000+"
    return "Без минуса, платёж до 6000"

df["risk_group"] = df.apply(risk_group, axis=1)
df["payment_group"] = pd.cut(
    df["payments"], [0, 2000, 4000, 6000, float("inf")], right=False,
    labels=["до 2000", "2000-3999", "4000-5999", "6000+"],
)

# 4. Считаем долю проблемных в каждой группе
def bad_share(column):
    t = df.groupby(column, observed=True)["is_bad"].agg(["size", "sum", "mean"])
    t.columns = ["loans", "bad", "bad_percent"]
    t["bad_percent"] = (t["bad_percent"] * 100).round(1)
    return t

for column in ["risk_group", "payment_group", "duration"]:
    print(bad_share(column), "\n")

# Держится ли находка про минус отдельно на закрытых и на текущих кредитах
df["closed"] = df["status"].isin(["A", "B"])
print(df.groupby(["closed", "was_negative"])["is_bad"].agg(["size", "sum"]), "\n")

# 5. Сохраняем таблицу для Power BI
# Платежи и средний остаток целые: пишем 3373, а не 3373.0,
# иначе Power BI с русскими настройками примет их за текст
for column in ["payments", "avg_balance_before"]:
    assert (df[column] % 1 == 0).all(), f"{column}: есть дробные значения"
    df[column] = df[column].astype(int)
df.drop(columns=["risk_group", "payment_group", "closed"]).to_csv(
    OUT / "loan_features.csv", index=False)

# 6. Графики
INK, GREY, MUTED, ACCENT = "#14213D", "#5B6778", "#A9B8CC", "#C8452D"
plt.rcParams["font.family"] = "Segoe UI"

def bar_chart(table, title, filename, highlight):
    labels = [str(x) for x in table.index]
    colors = [ACCENT if x in highlight else MUTED for x in labels]
    fig, ax = plt.subplots(figsize=(9, 0.8 * len(table) + 1.7), layout="constrained")
    bars = ax.barh(labels, table["bad_percent"], color=colors, height=0.55)
    notes = [f"{p:.1f}%  ({b} из {n})".replace(".", ",")
             for p, b, n in zip(table["bad_percent"], table["bad"], table["loans"])]
    ax.bar_label(bars, notes, padding=6, color=INK, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, table["bad_percent"].max() * 1.3)
    ax.xaxis.set_visible(False)
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=11, labelcolor=INK)
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", color=INK, pad=12)
    fig.supxlabel("Доля проблемных кредитов в группе", fontsize=10, color=GREY)
    fig.savefig(OUT / filename, dpi=150)
    plt.close(fig)

bar_chart(bad_share("risk_group").sort_values("bad_percent", ascending=False),
          "Минус на счёте до кредита: самый сильный признак риска",
          "risk_groups.png", ["Был минус на счёте"])
bar_chart(bad_share("payment_group"),
          "Чем больше платёж, тем чаще проблемы",
          "payment_groups.png", ["6000+"])
print("Готово, файлы в папке output")
