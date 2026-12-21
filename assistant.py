import os
from pathlib import Path

from ai_provider import ask_business_question, AIProviderError
from data_loader import load_csv_orders, DataLoadError
from sales_analyzer import analyze_sales_orders
from customer_analyzer import analyze_customers
from business_health import analyze_business_health


PROJECT_ROOT = Path(__file__).resolve().parent


def load_business_data():
    filename = os.environ.get("SALES_CSV_FILE")

    if filename:
        path = Path(filename)
    else:
        path = PROJECT_ROOT / "sample_sales_orders.csv"

    return load_csv_orders(path)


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


def run_ai_assistant():
    print()
    print("=" * 45)
    print("AI BUSINESS ASSISTANT")
    print("=" * 45)

    question = input("Enter your business question: ").strip()

    if not question:
        print("Business question cannot be empty.")
        return

    try:
        orders = load_business_data()

        provider = os.environ.get(
            "AI_PROVIDER", "mock"
        ).strip().lower()

        if provider != "mock":
            configured_file = os.environ.get("SALES_CSV_FILE")

            if configured_file:
                print("External AI is disabled for custom datasets.")
                print("Use the mock provider for private business data.")
                return

        response = ask_business_question(question, orders)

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
