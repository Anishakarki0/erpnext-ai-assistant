import sys

from data_loader import load_csv_orders, DataLoadError


def main():
    filename = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "sample_sales_orders.csv"
    )

    try:
        orders = load_csv_orders(filename)

    except DataLoadError as error:
        print(f"CSV validation failed: {error}")
        return 1

    print("CSV validation passed!")
    print(f"Validated Sales Orders: {len(orders)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
