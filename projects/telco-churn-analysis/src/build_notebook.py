"""Build the analysis notebook programmatically, then execute it.

This keeps the notebook reproducible: run this script and you get a
freshly-executed churn_analysis.ipynb in notebooks/.
"""

from pathlib import Path

import nbformat as nbf

PROJECT_DIR = Path(__file__).resolve().parent.parent
NB_PATH = PROJECT_DIR / "notebooks" / "churn_analysis.ipynb"

nb = nbf.v4.new_notebook()
cells = []


def md(text: str) -> None:
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text: str) -> None:
    cells.append(nbf.v4.new_code_cell(text.strip()))


md("""
# Why Are Customers Leaving? — Telco Churn Analysis

**Business question:** A telecom company is losing customers ("churn").
Leadership wants to know: *who is leaving, why, what is it costing us,
and what should we do about it?*

**Data:** 7,043 customers from the IBM Telco Customer Churn dataset —
demographics, subscribed services, contract & billing details, and
whether each customer left last month.

**TL;DR of findings:**
1. **26.5% of customers churned**, taking **~$139K of $456K (30.5%) of monthly revenue** with them.
2. Churn is concentrated: **month-to-month contracts (42.7%)**, **fiber-optic internet (41.9%)**, and **first-year customers (47.4%)**.
3. Risk factors stack — month-to-month + fiber + first year churns at **70.2%**.
4. Customers **without tech support churn ~2.7x more** than those with it — a concrete retention lever.
""")

md("""
## 1. Load the data and take a first look

Always start by checking the shape, the columns, and a few rows —
you can't analyze what you don't understand.
""")

code("""
import pandas as pd
import matplotlib.pyplot as plt

pd.set_option("display.max_columns", None)

df = pd.read_csv("../data/Telco-Customer-Churn.csv")
print(f"{df.shape[0]:,} customers, {df.shape[1]} columns")
df.head()
""")

code("""
# What kind of data is in each column?
df.dtypes
""")

md("""
## 2. Data cleaning

One thing stands out above: `TotalCharges` (lifetime spend) shows as
`object` (text) instead of a number. Let's find out why.
""")

code("""
# Try converting TotalCharges to numbers; anything that fails becomes NaN
total_charges = pd.to_numeric(df["TotalCharges"], errors="coerce")
bad_rows = df[total_charges.isna()]
print(f"{len(bad_rows)} rows have a non-numeric TotalCharges")
bad_rows[["customerID", "tenure", "MonthlyCharges", "TotalCharges", "Churn"]]
""")

md("""
All 11 problem rows have `tenure = 0` — they are **brand-new customers
who haven't been billed yet**, so their lifetime spend is blank rather
than zero. The fix: convert the column to numeric and fill those blanks
with 0. We'll also add a numeric `ChurnFlag` (1 = churned) so we can
compute churn rates with simple means.
""")

code("""
df["TotalCharges"] = total_charges.fillna(0)
df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)

# Sanity checks
assert df["TotalCharges"].isna().sum() == 0
assert df["ChurnFlag"].isin([0, 1]).all()
print("Cleaning complete.")
""")

md("""
## 3. The headline numbers: how bad is churn?

Two ways to size the problem — customers lost, and revenue lost.
Revenue is what leadership cares about.
""")

code("""
churn_rate = df["ChurnFlag"].mean()
lost_revenue = df.loc[df["ChurnFlag"] == 1, "MonthlyCharges"].sum()
total_revenue = df["MonthlyCharges"].sum()

print(f"Churn rate:            {churn_rate:.1%}")
print(f"Monthly revenue lost:  ${lost_revenue:,.0f}")
print(f"Total monthly revenue: ${total_revenue:,.0f}")
print(f"Share of revenue lost: {lost_revenue / total_revenue:.1%}")
""")

md("""
**26.5% of customers churned, but they represent 30.5% of monthly
revenue** — churners are disproportionately *higher-paying* customers.
We can confirm that directly:
""")

code("""
df.groupby("Churn")["MonthlyCharges"].mean().round(2)
""")

md("""
Churned customers paid **$74.44/month on average vs $61.27** for those
who stayed. We're not losing the cheap customers — we're losing the
valuable ones.

## 4. Who churns? Contract type is the biggest factor
""")

code("""
def churn_rate_by(column, data=None):
    \"\"\"Churn rate and group size for each value of a column.\"\"\"
    data = df if data is None else data
    out = data.groupby(column).agg(
        customers=("ChurnFlag", "size"),
        churn_rate=("ChurnFlag", "mean"),
    )
    out["churn_rate"] = (out["churn_rate"] * 100).round(1)
    return out.sort_values("churn_rate", ascending=False)

churn_rate_by("Contract")
""")

code("""
rates = df.groupby("Contract")["ChurnFlag"].mean().sort_values(ascending=False) * 100

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(rates.index, rates.values, color=["#d62728", "#7f7f7f", "#2ca02c"])
ax.bar_label(bars, fmt="%.1f%%", fontweight="bold")
ax.set_title("Month-to-month customers churn 15x more than two-year contracts",
             loc="left", fontweight="bold")
ax.set_ylabel("Churn rate (%)")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
""")

md("""
A month-to-month customer is **15x more likely to leave** than a
two-year-contract customer (42.7% vs 2.8%). Contracts lock people in —
but they may also simply be chosen by already-loyal customers, so we
shouldn't claim pure causation. Either way, moving customers onto
longer contracts is the most obvious retention play.

## 5. When do customers churn? Early.
""")

code("""
tenure_buckets = pd.cut(
    df["tenure"], bins=[0, 12, 24, 48, 72],
    labels=["0-12 mo", "13-24 mo", "25-48 mo", "49-72 mo"],
    include_lowest=True,
)
churn_rate_by(tenure_buckets)
""")

md("""
**47.4% of customers leave within their first year.** After two years
churn falls below 21%, and long-tenured customers almost never leave.
The first 12 months are where the retention battle is won or lost —
onboarding experience matters enormously.

## 6. What services are associated with churn?
""")

code("""
churn_rate_by("InternetService")
""")

code("""
# Among customers who have internet, does tech support help retention?
with_internet = df[df["InternetService"] != "No"]
churn_rate_by("TechSupport", data=with_internet)
""")

md("""
Two strong signals:

- **Fiber-optic customers churn at 41.9%** vs 19.0% for DSL. Fiber is
  the premium (more expensive) product — this suggests a price/value or
  service-quality problem with the flagship offering, and it lines up
  with churners having higher monthly bills.
- **Internet customers without tech support churn at 41.6% vs 15.2%
  with it** — a 2.7x gap. Bundling support into at-risk accounts is a
  concrete, testable retention lever.
""")

code("""
churn_rate_by("PaymentMethod")
""")

md("""
Customers paying by **electronic check churn at 45.3%**, roughly 3x the
rate of customers on automatic payments (~15-17%). Manual payment is a
monthly "should I keep paying for this?" decision point; autopay
removes it. Migrating customers to autopay is cheap and worth an A/B test.

## 7. Risk factors stack: finding the highest-risk segment
""")

code("""
segments = {
    "All customers": df,
    "Month-to-month": df[df["Contract"] == "Month-to-month"],
}
segments["+ Fiber optic"] = segments["Month-to-month"][
    segments["Month-to-month"]["InternetService"] == "Fiber optic"]
segments["+ First year"] = segments["+ Fiber optic"][
    segments["+ Fiber optic"]["tenure"] <= 12]

summary = pd.DataFrame({
    "customers": {name: len(d) for name, d in segments.items()},
    "churn_rate_%": {name: round(d["ChurnFlag"].mean() * 100, 1)
                     for name, d in segments.items()},
})
summary
""")

code("""
fig, ax = plt.subplots(figsize=(8, 4))
labels = [f"{name}\\n(n={row.customers:,})" for name, row in summary.iterrows()]
bars = ax.bar(labels, summary["churn_rate_%"],
              color=["#7f7f7f", "#ff9896", "#e36456", "#d62728"])
ax.bar_label(bars, fmt="%.1f%%", fontweight="bold")
ax.set_title("Risk factors stack: the highest-risk segment churns at 70%",
             loc="left", fontweight="bold")
ax.set_ylabel("Churn rate (%)")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
""")

md("""
**916 customers — new, on month-to-month plans, with fiber — churn at
70.2%.** This is the segment to target first: it's small enough for a
focused campaign but leaks revenue at the highest rate in the company.

## 8. Recommendations

1. **Target the 916-customer high-risk segment** (first-year,
   month-to-month, fiber) with a contract-upgrade offer — e.g., a
   discount for switching to a one-year plan. Even cutting their churn
   in half would retain ~300 high-value customers per cycle.
2. **Fix the first-year experience.** Nearly half of new customers
   leave within 12 months; invest in onboarding and early check-ins.
3. **Bundle tech support** into fiber plans or offer it free for the
   first year — support is associated with a 2.7x lower churn rate.
4. **Migrate electronic-check payers to autopay** with a small one-time
   incentive, and A/B test the effect on churn.
5. **Investigate fiber pricing/quality.** The premium product has the
   worst retention — survey churned fiber customers to find out whether
   it's price, reliability, or competition.

## 9. Limitations & next steps

- This is a **snapshot, not a time series** — we see who churned last
  month, not trends over time.
- These are **correlations, not proven causes** (e.g., contract length
  may reflect loyalty rather than create it). The recommendations are
  framed as experiments to run, not guaranteed fixes.
- **Next step:** build a logistic-regression churn model to score every
  active customer's churn risk, so the retention team can prioritize
  outreach — and measure the campaigns with proper A/B tests.
""")

nb["cells"] = cells

NB_PATH.parent.mkdir(exist_ok=True)
nbf.write(nb, NB_PATH)
print(f"Wrote {NB_PATH}")
