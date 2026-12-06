import sys
import os
import subprocess
import re
from decimal import Decimal, InvalidOperation
from datetime import date


def clear_screen():
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "cls"])
    else:
        subprocess.run(["clear"])


def get_string(key: str) -> str:
    while True:
        string = input(f"{key.capitalize()}: ").strip()

        if string == "":
            print(f"{key.capitalize()} cannot be empty. Please try again.")
            continue

        return string


def get_date() -> str:
    while True:
        d = re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}",
            input("Enter the date of transaction (YYYY-MM-DD): ")
        )

        if d is None:
            print("Date must follow the format YYYY-MM-DD.")
            continue

        try:
            transaction_date = date.fromisoformat(d.group())
            return str(transaction_date)

        except ValueError:
            print("This date is not on the calendar. Please try again.")


def add_transaction(transaction_id: int) -> dict:
    transaction = {}

    error_message = (
        "\nInvalid amount. The amount must meet the following criteria:\n"
        "- Must be a valid, finite number.\n"
        "- Must be greater than zero.\n"
        "- Must contain no more than two decimal places.\n"
        "Please try again.\n"
    )

    print("\n========== ADD TRANSACTION ==========\n")

    transaction["description"] = get_string("description")

    while True:
        try:
            amount = Decimal(input("Enter amount (JMD): "))

            if (
                not amount.is_finite()
                or amount <= 0
                or amount.as_tuple().exponent < -2
            ):
                print(error_message)
                continue

            transaction["amount"] = amount
            break

        except InvalidOperation:
            print(error_message)

    choices = ["income", "expense"]

    while True:
        type_ = input("Type (Income or expense): ").strip().lower()

        if type_ not in choices:
            print(
                "The transaction type must be either income or expense. "
                "Please try again."
            )
            continue

        transaction["type"] = type_
        break

    transaction["category"] = get_string("category")
    transaction["date"] = get_date()
    transaction["id"] = transaction_id

    return transaction


def view_transactions():
    print("View transactions selected.")


def search_transactions():
    print("Search transactions selected.")


def edit_transaction():
    print("Edit transaction selected.")


def delete_transaction():
    print("Delete transaction selected.")


def display_menu():
    print("""
========== PYLEDGER ==========
Personal Finance Management System

1. Add Transaction
2. View Transactions
3. Search Transactions
4. Edit Transaction
5. Delete Transaction
0. Exit
""")


def main():
    next_id = 1
    transactions = []

    while True:
        clear_screen()
        display_menu()

        option = input("Select an option: ").strip()

        match option:
            case "1":
                transactions.append(add_transaction(next_id))
                print(f"\nTransaction #{next_id} successfully added.")
                next_id += 1

            case "2":
                view_transactions()

            case "3":
                search_transactions()

            case "4":
                edit_transaction()

            case "5":
                delete_transaction()

            case "0":
                print("Thanks for using PyLedger.")
                sys.exit(0)

            case _:
                print("Invalid option. Please select 1-5 or 0 to exit.")

        input("\nPress Enter to return to the menu...")


if __name__ == "__main__":
    main()