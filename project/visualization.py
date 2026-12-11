from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


PROJECT = Path(__file__).resolve().parent
df = pd.read_csv(PROJECT / "decisions.csv")
summary = pd.read_csv(PROJECT / "eda_summary.csv")

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.titlesize"] = 14


def save(fig: plt.Figure, name: str) -> None:
    fig.tight_layout()
    fig.savefig(PROJECT / name, dpi=150, bbox_inches="tight")
    plt.close(fig)


# 1. Как распределяются исходы заявок?
decision_labels = {1: "Выдано", 2: "Одобрено без получения", 3: "Отказано"}
decision_codes = [1, 2, 3]
decision_counts = df["action_taken"].value_counts().reindex(decision_codes, fill_value=0)
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(
    [decision_labels[code] for code in decision_codes],
    decision_counts.values,
    color=["#2ca02c", "#ffb000", "#d62728"],
)
ax.set_title("Распределение ипотечных решений")
ax.set_xlabel("Решение по заявке")
ax.set_ylabel("Количество записей")
ax.bar_label(bars, padding=3)
save(fig, "decisions_distribution.png")


# 2. Как различаются суммы кредитов между исходами?
medians = df.groupby("action_taken")["loan_amount"].median().reindex(decision_codes)
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(
    [decision_labels[code] for code in decision_codes],
    medians.values,
    color=["#2ca02c", "#ffb000", "#d62728"],
)
ax.set_title("Медианная сумма кредита по решениям")
ax.set_xlabel("Результат рассмотрения")
ax.set_ylabel("Медианная сумма кредита, USD")
ax.bar_label(bars, fmt="%.0f", padding=3)
save(fig, "median_loan_amount.png")


# 3. Как изменяется доля отказов между диапазонами суммы?
fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(summary["loan_group"], summary["denial_rate"], color="#0072B2")
ax.set_title("Доля отказов по диапазонам суммы кредита")
ax.set_xlabel("Диапазон суммы кредита, USD")
ax.set_ylabel("Доля отказов, %")
ax.set_ylim(0, 20)
ax.bar_label(bars, fmt="%.2f%%", padding=3)
ax.tick_params(axis="x", rotation=20)
save(fig, "denial_rate.png")


# 4. Сколько записей входит в каждый диапазон?
fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(summary["loan_group"], summary["total"], color="#56B4E9")
ax.set_title("Количество заявок по диапазонам суммы")
ax.set_xlabel("Диапазон суммы кредита, USD")
ax.set_ylabel("Количество записей")
ax.bar_label(bars, padding=3)
ax.tick_params(axis="x", rotation=20)
save(fig, "group_sizes.png")


# 5. Меняется ли общая доля отказов после исключения неизвестного дохода?
analysis = df[df["action_taken"].isin([1, 2, 3])].dropna(subset=["loan_amount"])
known_income = analysis.dropna(subset=["income"])
all_rate = (analysis["action_taken"].eq(3).mean()) * 100
known_rate = (known_income["action_taken"].eq(3).mean()) * 100
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(
    ["Все записи", "Известный доход"],
    [all_rate, known_rate],
    color=["#0072B2", "#E69F00"],
)
ax.set_title("Проверка чувствительности")
ax.set_ylabel("Доля отказов, %")
ax.set_ylim(0, 12)
ax.bar_label(bars, fmt="%.2f%%", padding=3)
save(fig, "sensitivity.png")

print("Созданы графики: decisions_distribution.png, median_loan_amount.png,")
print("denial_rate.png, group_sizes.png, sensitivity.png")
