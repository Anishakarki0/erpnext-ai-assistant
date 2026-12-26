import os
from pathlib import Path

from ai_provider import (
    ask_business_question,
    ask_demo_question,
    AIProviderError,
)
from privacy_policy import (
    DataSource,
    APPROVED_DEMO_QUESTIONS,
    get_demo_orders,
)
from data_loader import load_csv_orders, DataLoadError
from erpnext_connector import (
    ERPNextConnector,
    ERPNextConnectorError,
)
from dataset_scope import validate_dataset_scope
from analytics_engine import validate_orders
from sales_analyzer import analyze_sales_orders
from customer_analyzer import analyze_customers
from business_health import analyze_business_health


PROJECT_ROOT = Path(__file__).resolve().parent


def get_data_source():
    """Resolve an explicit source or preserve legacy CSV selection."""

    configured = os.environ.get("BUSINESS_DATA_SOURCE")

    if configured is None:
        if os.environ.get("SALES_CSV_FILE"):
            return DataSource.CSV

        return DataSource.DEMO

    sources = {
        "demo": DataSource.DEMO,
        "csv": DataSource.CSV,
        "erpnext": DataSource.ERPNEXT,
    }

    source = sources.get(configured.strip().lower())

    if source is None:
        raise DataLoadError(
            "BUSINESS_DATA_SOURCE must be demo, csv or erpnext."
        )

    return source


def get_required_setting(name):
    """Read required configuration without exposing its value."""

    value = os.environ.get(name, "").strip()

    if not value:
        raise DataLoadError(
            f"{name} is not configured."
        )

    return value


def load_erpnext_orders():
    """Retrieve scoped Sales Orders through the read-only connector."""

    from datetime import date

    company = get_required_setting("ERPNEXT_COMPANY")
    currency = get_required_setting("ERPNEXT_CURRENCY")
    from_date = get_required_setting("ERPNEXT_FROM_DATE")
    to_date = get_required_setting("ERPNEXT_TO_DATE")

    if (
        len(currency) != 3
        or not currency.isascii()
        or not currency.isalpha()
    ):
        raise DataLoadError("Invalid ERPNext currency code.")

    currency = currency.upper()

    try:
        start = date.fromisoformat(from_date)
        end = date.fromisoformat(to_date)
    except ValueError:
        raise DataLoadError(
            "ERPNext dates must use YYYY-MM-DD format."
        ) from None

    if (
        start.isoformat() != from_date
        or end.isoformat() != to_date
    ):
        raise DataLoadError(
            "ERPNext dates must use YYYY-MM-DD format."
        )

    if start > end:
        raise DataLoadError("Invalid ERPNext date range.")

    try:
        connector = ERPNextConnector()
        connector.check_connection()

        orders = connector.get_sales_orders(
            company=company,
            currency=currency,
            from_date=from_date,
            to_date=to_date,
        )

        orders = validate_orders(orders)
        scope = validate_dataset_scope(orders)

        if orders and (
            not scope["scope_verified"]
            or scope["company"] != company
            or scope["currency"] != currency
        ):
            raise DataLoadError(
                "ERPNext dataset does not match the requested scope."
            )

        return orders

    except ERPNextConnectorError as error:
        raise DataLoadError(str(error)) from None

    except ValueError:
        raise DataLoadError(
            "Invalid ERPNext configuration or business data."
        ) from None


def load_business_data():
    source = get_data_source()

    if source is DataSource.CSV:
        filename = get_required_setting("SALES_CSV_FILE")
        return load_csv_orders(Path(filename))

    if source is DataSource.ERPNEXT:
        return load_erpnext_orders()

    if source is DataSource.DEMO:
        return get_demo_orders()

    raise DataLoadError("Unsupported business data source.")


def show_menu():
    print()
    print("=" * 45)
    print("ERPNext AI Business Assistant")
    print("=" * 45)
    print("1. Sales Analysis")
    print("2. Customer Analysis")
    print("3. Business Health")
    print("4. Ask AI Business Assistant")
    print("5. Exit")
    print()


def run_analysis(report):
    try:
        orders = load_business_data()
        report(orders)

    except DataLoadError as error:
        print(f"Unable to load business data: {error}")

    except ValueError:
        print("Analysis failed. Please check your business data.")


def select_demo_question():
    """Display approved questions without accepting free text."""

    options = tuple(APPROVED_DEMO_QUESTIONS.items())

    print("Data source: Synthetic demonstration")
    print("External AI receives approved synthetic data only.")
    print()

    for index, (_, question) in enumerate(options, start=1):
        print(f"{index}. {question}")

    print("0. Return to main menu")
    print()

    choices = {
        str(index): question_id
        for index, (question_id, _) in enumerate(
            options, start=1
        )
    }

    choice = input(
        f"Select a business question (0-{len(options)}): "
    ).strip()

    if choice == "0":
        return None

    if choice not in choices:
        print("Invalid demonstration question selection.")
        return None

    return choices[choice]


def run_ai_assistant():
    print()
    print("=" * 45)
    print("AI BUSINESS ASSISTANT")
    print("=" * 45)

    try:
        source = get_data_source()

        provider = os.environ.get(
            "AI_PROVIDER", "mock"
        ).strip().lower()

        if provider not in ("mock", "openai", "gemini"):
            print("Invalid AI provider configuration.")
            return

        if provider in ("openai", "gemini"):
            if source is not DataSource.DEMO:
                print("External AI is disabled for private datasets.")
                print("Use the mock provider for local analysis.")
                return

            print(f"AI provider: {provider}")
            question_id = select_demo_question()

            if question_id is None:
                return

            response = ask_demo_question(question_id)

        else:
            print(f"Data source: {source.value}")
            print("Mode: Local summary (not generative AI)")
            print("No business data is sent to an external AI provider.")

            orders = load_business_data()

            response = ask_business_question(
                "Summarize business performance",
                orders,
            )

        print()
        print(response)

    except DataLoadError as error:
        print(f"Unable to load business data: {error}")

    except AIProviderError as error:
        print(f"AI provider error: {error}")

    except ValueError:
        print("Unable to analyze the supplied business data.")


def main():
    reports = {
        "1": analyze_sales_orders,
        "2": analyze_customers,
        "3": analyze_business_health,
    }

    try:
        while True:
            show_menu()

            choice = input(
                "Enter your choice (1-5): "
            ).strip()

            if choice in reports:
                run_analysis(reports[choice])

            elif choice == "4":
                run_ai_assistant()

            elif choice == "5":
                print("Thank you for using ERPNext AI Business Assistant!")
                break

            else:
                print("Invalid choice. Please enter a number from 1 to 5.")

    except (KeyboardInterrupt, EOFError):
        print()
        print("ERPNext AI Business Assistant closed.")


if __name__ == "__main__":
    main()
