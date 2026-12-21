import os
from pathlib import Path

from data_loader import load_csv_orders


PROJECT_ROOT = Path(__file__).resolve().parent


def load_sales_orders(filename=None):
    if filename is None:
        filename = os.environ.get("SALES_CSV_FILE")

    if not filename:
        filename = PROJECT_ROOT / "sample_sales_orders.csv"

    return load_csv_orders(filename)


def __getattr__(name):
    if name == "sales_orders":
        return load_sales_orders()

    raise AttributeError(name)
