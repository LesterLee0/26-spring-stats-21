"""Generate the summary charts used in the README.

Run from the project root:  python src/make_charts.py
Charts are saved as PNGs into the charts/ folder.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
CHARTS_DIR = PROJECT_DIR / "charts"

GREEN = "#2ca02c"
RED = "#d62728"
GRAY = "#7f7f7f"


def load_clean() -> pd.DataFrame:
    df = pd.read_csv(PROJECT_DIR / "data" / "Telco-Customer-Churn.csv")
    # TotalCharges is read as text because 11 brand-new customers
    # (tenure 0) have a blank instead of a number.
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df["TotalCharges"] = df["TotalCharges"].fillna(0)
    df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)
    return df


def style_axis(ax, title: str) -> None:
    ax.set_title(title, fontsize=13, fontweight="bold", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.yaxis.grid(True, alpha=0.3)
    ax.set_axisbelow(True)


def churn_by_contract(df: pd.DataFrame) -> None:
    rates = df.groupby("Contract")["ChurnFlag"].mean().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    colors = [RED, GRAY, GREEN]
    bars = ax.bar(rates.index, rates.values * 100, color=colors)
    ax.bar_label(bars, fmt="%.1f%%", fontweight="bold")
    style_axis(ax, "Month-to-month customers churn 15x more than two-year contracts")
    ax.set_ylabel("Churn rate (%)")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "churn_by_contract.png", dpi=150)
    plt.close(fig)


def churn_by_tenure(df: pd.DataFrame) -> None:
    buckets = pd.cut(
        df["tenure"],
        bins=[0, 12, 24, 48, 72],
        labels=["0-12 mo", "13-24 mo", "25-48 mo", "49-72 mo"],
        include_lowest=True,
    )
    rates = df.groupby(buckets, observed=True)["ChurnFlag"].mean()
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(rates.index.astype(str), rates.values * 100,
                  color=[RED, "#ff9896", GRAY, GREEN])
    ax.bar_label(bars, fmt="%.1f%%", fontweight="bold")
    style_axis(ax, "Nearly half of first-year customers leave")
    ax.set_ylabel("Churn rate (%)")
    ax.set_xlabel("Customer tenure")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "churn_by_tenure.png", dpi=150)
    plt.close(fig)


def churn_drivers(df: pd.DataFrame) -> None:
    """Side-by-side comparison of the three strongest churn drivers."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.5), sharey=True)

    internet = df.groupby("InternetService")["ChurnFlag"].mean() * 100
    internet = internet.reindex(["Fiber optic", "DSL", "No"])
    bars = axes[0].bar(internet.index, internet.values, color=[RED, GRAY, GREEN])
    axes[0].bar_label(bars, fmt="%.1f%%", fontweight="bold")
    style_axis(axes[0], "Internet service")
    axes[0].set_ylabel("Churn rate (%)")

    with_internet = df[df["InternetService"] != "No"]
    support = with_internet.groupby("TechSupport")["ChurnFlag"].mean() * 100
    support = support.reindex(["No", "Yes"])
    bars = axes[1].bar(["No tech support", "Has tech support"], support.values,
                       color=[RED, GREEN])
    axes[1].bar_label(bars, fmt="%.1f%%", fontweight="bold")
    style_axis(axes[1], "Tech support (internet customers)")

    payment = df.groupby("PaymentMethod")["ChurnFlag"].mean() * 100
    payment = payment.sort_values(ascending=False)
    labels = [p.replace(" (automatic)", "\n(automatic)") for p in payment.index]
    bars = axes[2].bar(labels, payment.values, color=[RED, GRAY, GRAY, GREEN])
    axes[2].bar_label(bars, fmt="%.1f%%", fontweight="bold")
    axes[2].tick_params(axis="x", labelsize=8)
    style_axis(axes[2], "Payment method")

    fig.suptitle("What drives churn: fiber service, no support, manual payments",
                 fontsize=14, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(CHARTS_DIR / "churn_drivers.png", dpi=150)
    plt.close(fig)


def risk_segment(df: pd.DataFrame) -> None:
    """Show how churn risk compounds as risk factors stack up."""
    overall = df["ChurnFlag"].mean()
    mtm = df[df["Contract"] == "Month-to-month"]
    mtm_fiber = mtm[mtm["InternetService"] == "Fiber optic"]
    mtm_fiber_new = mtm_fiber[mtm_fiber["tenure"] <= 12]

    segments = [
        ("All customers", overall, len(df)),
        ("Month-to-month", mtm["ChurnFlag"].mean(), len(mtm)),
        ("+ Fiber optic", mtm_fiber["ChurnFlag"].mean(), len(mtm_fiber)),
        ("+ First year", mtm_fiber_new["ChurnFlag"].mean(), len(mtm_fiber_new)),
    ]

    labels = [f"{name}\n(n={n:,})" for name, _, n in segments]
    values = [rate * 100 for _, rate, _ in segments]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(labels, values, color=[GRAY, "#ff9896", "#e36456", RED])
    ax.bar_label(bars, fmt="%.1f%%", fontweight="bold")
    style_axis(ax, "Risk factors stack: the highest-risk segment churns at 70%")
    ax.set_ylabel("Churn rate (%)")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "risk_segment.png", dpi=150)
    plt.close(fig)


def main() -> None:
    CHARTS_DIR.mkdir(exist_ok=True)
    df = load_clean()
    churn_by_contract(df)
    churn_by_tenure(df)
    churn_drivers(df)
    risk_segment(df)
    print(f"Saved 4 charts to {CHARTS_DIR}")


if __name__ == "__main__":
    main()
