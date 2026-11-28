import csv
import sys

filename = sys.argv[1] if len(sys.argv) > 1 else "sales_orders.csv"

aliases = {
    "Sales Order ID": "name",
    "Customer Name": "customer",
    "Grand Total": "grand_total",
    "Status": "status"
}

required = {"name", "customer", "grand_total", "status"}

with open(filename, newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    columns = {aliases.get(col, col) for col in (reader.fieldnames or [])}
    missing = required - columns

    if missing:
        print("Missing columns:", ", ".join(sorted(missing)))
        sys.exit(1)
    else:
        errors = []

        for row_number, row in enumerate(reader, start=2):
            amount = row.get("grand_total", row.get("Grand Total", ""))

            try:
                float(amount)
            except (ValueError, TypeError):
                errors.append(
                    f"Row {row_number}: Invalid grand_total: {amount}"
                )

        if errors:
            print("CSV validation failed!")
            for error in errors:
                print(error)
            sys.exit(1)
        else:
            print("CSV validation passed!")
