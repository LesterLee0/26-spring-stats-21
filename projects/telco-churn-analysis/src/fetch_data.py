"""Download the IBM Telco Customer Churn dataset.

Run this once to (re)download the raw data into the data/ folder.
The dataset is 7,043 customers of a fictional telecom company, with
demographics, subscribed services, billing info, and whether they churned.
"""

from pathlib import Path
from urllib.request import urlretrieve

DATA_URL = (
    "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/"
    "master/data/Telco-Customer-Churn.csv"
)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_FILE = DATA_DIR / "Telco-Customer-Churn.csv"


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    print(f"Downloading {DATA_URL} ...")
    urlretrieve(DATA_URL, DATA_FILE)
    print(f"Saved to {DATA_FILE}")


if __name__ == "__main__":
    main()
