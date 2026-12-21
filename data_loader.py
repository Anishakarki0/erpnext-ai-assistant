import csv
from pathlib import Path

from analytics_engine import validate_orders
from dataset_scope import validate_dataset_scope


class DataLoadError(ValueError):
    pass


COLUMN_ALIASES = {
    "Sales Order ID": "name",
    "Customer Name": "customer",
    "Grand Total": "grand_total",
    "Status": "status",
    "Company": "company",
    "Currency": "currency",
    "Transaction Date": "transaction_date",
}

REQUIRED_COLUMNS = {
    "name",
    "customer",
    "grand_total",
    "status",
}

MAX_RECORDS = 50000


def load_csv_orders(filename):
    try:
        path = Path(filename)

        with path.open(
            "r",
            newline="",
            encoding="utf-8-sig",
        ) as file:
            reader = csv.reader(file, strict=True)
            headers = next(reader, None)

            if not headers:
                raise DataLoadError(
                    "CSV file does not contain a header."
                )

            columns = [
                COLUMN_ALIASES.get(
                    header.strip(),
                    header.strip(),
                )
                for header in headers
            ]

            if any(not column for column in columns):
                raise DataLoadError(
                    "CSV contains an empty column name."
                )

            if len(columns) != len(set(columns)):
                raise DataLoadError(
                    "CSV contains duplicate columns."
                )

            if not REQUIRED_COLUMNS.issubset(columns):
                raise DataLoadError(
                    "CSV is missing required Sales Order columns."
                )

            if ("company" in columns) != ("currency" in columns):
                raise DataLoadError(
                    "Company and currency columns must appear together."
                )

            orders = []

            for row in reader:
                if not row:
                    continue

                if len(row) != len(columns):
                    raise DataLoadError(
                        f"Malformed CSV record near line {reader.line_num}."
                    )

                if len(orders) >= MAX_RECORDS:
                    raise DataLoadError(
                        "CSV exceeds the supported record limit."
                    )

                orders.append(dict(zip(columns, row)))

    except DataLoadError:
        raise

    except FileNotFoundError:
        raise DataLoadError(
            "Sales Order CSV file was not found."
        ) from None

    except (OSError, UnicodeError, csv.Error, TypeError, ValueError):
        raise DataLoadError(
            "Unable to read the Sales Order CSV file."
        ) from None

    try:
        orders = validate_orders(orders)
        validate_dataset_scope(orders)

    except ValueError:
        raise DataLoadError(
            "CSV contains invalid Sales Order data."
        ) from None

    return orders
