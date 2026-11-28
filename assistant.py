import subprocess
import sys

from ai_provider import ask_business_question, AIProviderError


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


def run_analysis(script):
    try:
        subprocess.run(
            [sys.executable, script],
            check=True
        )
    except subprocess.CalledProcessError:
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
        from sales_data import sales_orders

        response = ask_business_question(
            question,
            sales_orders
        )

        print()
        print(response)

    except (ValueError, AIProviderError) as error:
        print(f"Error: {error}")

    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Unable to load business data: {error}")


def main():
    while True:
        show_menu()
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            run_analysis("sales_analyzer.py")

        elif choice == "2":
            run_analysis("customer_analyzer.py")

        elif choice == "3":
            run_analysis("business_health.py")

        elif choice == "4":
            run_ai_assistant()

        elif choice == "5":
            print("Thank you for using ERPNext AI Business Assistant!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
