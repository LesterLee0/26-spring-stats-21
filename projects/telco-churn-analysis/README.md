# Why Are Customers Leaving? — Telco Customer Churn Analysis

An end-to-end data analysis answering a real business question: **a telecom
company is losing 1 in 4 customers — who is leaving, why, what does it cost,
and what should the business do about it?**

Built with Python (pandas + matplotlib) on the IBM Telco Customer Churn
dataset (7,043 customers). The full analysis, with every step explained, is in
[`notebooks/churn_analysis.ipynb`](notebooks/churn_analysis.ipynb).

---

## Key findings

**1. Churn costs more than it looks like.** 26.5% of customers churned, but
they took **30.5% of monthly revenue (~$139K of $456K)** with them — churners
pay $74/month on average vs $61 for customers who stay. The company is losing
its *higher-value* customers.

**2. Contract type is the single biggest churn factor.**

![Churn by contract](charts/churn_by_contract.png)

Month-to-month customers churn at **42.7%** — 15x the rate of two-year
contract customers (2.8%).

**3. Churn happens early.** Nearly half (**47.4%**) of customers leave within
their first 12 months; after two years, churn drops below 21%.

![Churn by tenure](charts/churn_by_tenure.png)

**4. Fiber internet, no tech support, and manual payments all signal risk.**

![Churn drivers](charts/churn_drivers.png)

- Fiber-optic customers churn at **41.9%** vs 19.0% for DSL — the premium
  product has the worst retention.
- Internet customers **without tech support churn 2.7x more** (41.6% vs 15.2%).
- Electronic-check payers churn at **45.3%**, ~3x the rate of autopay customers.

**5. Risk factors stack.** Customers who are new **and** month-to-month
**and** on fiber churn at **70.2%** — a clearly defined segment of 916
customers to target first.

![Risk segment](charts/risk_segment.png)

## Recommendations

1. Offer the 916-customer high-risk segment a discounted upgrade to annual
   contracts — halving their churn retains ~300 high-value customers.
2. Invest in first-year onboarding; that's where half of all churn happens.
3. Bundle tech support into fiber plans (or free for year one) and A/B test it.
4. Incentivize electronic-check payers to switch to autopay.
5. Survey churned fiber customers: is it price, reliability, or competitors?

## Project structure

```
telco-churn-analysis/
├── data/Telco-Customer-Churn.csv     # raw data (7,043 customers)
├── notebooks/churn_analysis.ipynb    # full analysis with explanations
├── charts/                           # summary charts (PNG)
└── src/
    ├── fetch_data.py                 # re-download the raw dataset
    ├── make_charts.py                # regenerate the README charts
    └── build_notebook.py             # rebuild + re-execute the notebook
```

## How to run

```bash
pip install pandas matplotlib jupyter nbformat
python src/fetch_data.py      # download the data
python src/make_charts.py     # regenerate charts
jupyter notebook notebooks/churn_analysis.ipynb
```

## Skills demonstrated

- **Data cleaning:** diagnosed why `TotalCharges` loaded as text (11 blank
  values from brand-new customers) and fixed it with documented reasoning
- **Exploratory analysis:** pandas groupby/aggregation, segmentation, binning
- **Visualization:** clear, labeled matplotlib charts that lead with the takeaway
- **Business framing:** translated churn rates into revenue impact and a
  prioritized, testable set of recommendations
- **Honest statistics:** correlation vs causation caveats, segment sample sizes
  shown, limitations stated

## Data source

[IBM Telco Customer Churn](https://github.com/IBM/telco-customer-churn-on-icp4d)
— a public sample dataset of a fictional telecom company.
