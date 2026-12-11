from pathlib import Path

import pandas as pd


PROJECT = Path(__file__).resolve().parent
DATA_FILE = PROJECT / "decisions.csv"
SUMMARY_FILE = PROJECT / "eda_summary.csv"

GROUP_BINS = [0, 300_000, 500_000, 750_000, 1_000_000, float("inf")]
GROUP_LABELS = [
    "До 300000",
    "300000–499999",
    "500000–749999",
    "750000–999999",
    "От 1000000",
]


def main() -> None:
    df = pd.read_csv(DATA_FILE)
    required = {"source_row", "action_taken", "loan_amount", "income"}
    missing_columns = required - set(df.columns)
    if missing_columns:
        raise ValueError(f"Не хватает столбцов: {sorted(missing_columns)}")

    print(f"Количество записей: {len(df)}")
    print("\nПропуски:")
    print(df.isna().sum())
    print("\nРаспределение решений:")
    print(df["action_taken"].value_counts().sort_index())
    print("\nСтатистика суммы кредита:")
    print(df["loan_amount"].describe())

    analysis = df[df["action_taken"].isin([1, 2, 3])].dropna(
        subset=["loan_amount"]
    ).copy()
    analysis["loan_group"] = pd.cut(
        analysis["loan_amount"],
        bins=GROUP_BINS,
        labels=GROUP_LABELS,
        right=False,
        include_lowest=True,
    )
    analysis["denied"] = analysis["action_taken"].eq(3)

    summary = (
        analysis.groupby("loan_group", observed=False)
        .agg(
            total=("action_taken", "size"),
            denied=("denied", "sum"),
        )
        .reset_index()
    )
    summary["denial_rate"] = (
        summary["denied"] / summary["total"] * 100
    ).round(2)

    assert len(analysis) == 6_830
    assert int(analysis["denied"].sum()) == 691
    assert int(summary["total"].sum()) == len(analysis)
    assert int(summary["denied"].sum()) == int(analysis["denied"].sum())

    summary.to_csv(SUMMARY_FILE, index=False)

    known_income = analysis.dropna(subset=["income"])
    all_rate = analysis["denied"].mean() * 100
    known_rate = known_income["denied"].mean() * 100

    print("\nСводка по группам:")
    print(summary.to_string(index=False))
    print(f"\nОбщая доля отказов: {all_rate:.2f}%")
    print(
        "С известным доходом: "
        f"{len(known_income)} записей, "
        f"{int(known_income['denied'].sum())} отказов, "
        f"{known_rate:.2f}%"
    )
    print(f"Разница: {all_rate - known_rate:.2f} п.п.")
    print(f"\nТаблица сохранена: {SUMMARY_FILE.name}")


if __name__ == "__main__":
    main()
