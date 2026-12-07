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


def has_transactions(transactions: list) -> bool:
    if not transactions:
        print("No transactions available.")
        return False
    return True


def get_transaction_id(option: str, transactions: list) -> int | None:
    actions = {
        "3": "search for",
        "4": "edit",
        "5": "delete"
    }
    while True:
        try:
            transaction_id = int(input(
                f"Enter the ID of the transaction to "
                f"{actions[option]} (0 to cancel): "
            ))
        except ValueError:
            print("The ID must be an integer.")
            continue

        if transaction_id == 0:
            print("Operation cancelled.")
            return None

        if transaction_id < 0:
            print("The ID must be positive.")
            continue

        if not any(
            transaction_id == transaction["id"]
            for transaction in transactions
        ):
            print(f"Transaction #{transaction_id} was not found.")
            continue

        return transaction_id


def get_string(key: str) -> str:
    while True:
        string = input(f"{key.capitalize()}: ").strip()
        if not string:
            print(f"{key.capitalize()} cannot be empty. Please try again.")
            continue
        return string


def get_description() -> str:
    return get_string("description")


def get_category() -> str:
    return get_string("category")


def get_amount() -> Decimal:
    error_message = (
        "\nInvalid amount. The amount must meet the following criteria:\n"
        "- Must be a valid, finite number.\n"
        "- Must be greater than zero.\n"
        "- Must contain no more than two decimal places.\n"
        "Please try again.\n"
    )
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
            return amount
        except InvalidOperation:
            print(error_message)


def get_type() -> str:
    choices = ["income", "expense"]
    while True:
        type_ = input("Type (Income or expense): ").strip().lower()
        if type_ not in choices:
            print("The transaction type must be either income or expense.")
            continue
        return type_


def get_date() -> str:
    while True:
        d = re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}",
            input("Enter the date of transaction (YYYY-MM-DD): ").strip()
        )
        if d is None:
            print("Date must follow the format YYYY-MM-DD.")
            continue
        try:
            return str(date.fromisoformat(d.group()))
        except ValueError:
            print("This date is not on the calendar. Please try again.")


def add_transaction(transaction_id: int) -> dict:
    print("\n========== ADD TRANSACTION ==========\n")
    transaction = {
        "description": get_description(),
        "amount": get_amount(),
        "type": get_type(),
        "category": get_category(),
        "date": get_date(),
        "id": transaction_id
    }
    return transaction


def view_transactions(transactions):
    print("\n========== ALL TRANSACTIONS ==========\n")
    for transaction in transactions:
        print(
            f"ID: {transaction['id']}\n"
            f"Description: {transaction['description']}\n"
            f"Amount: JMD {transaction['amount']:,.2f}\n"
            f"Type: {transaction['type'].capitalize()}\n"
            f"Category: {transaction['category']}\n"
            f"Date: {transaction['date']}\n"
        )
        print("-" * 40)
    print(f"The total number of transactions is {len(transactions)}.")


def search_transactions(transaction_id: int, transactions):
    for transaction in transactions:
        if transaction_id == transaction["id"]:
            print("-" * 40)
            return (
                f"\nID: {transaction['id']}\n"
                f"Description: {transaction['description']}\n"
                f"Amount: JMD {transaction['amount']:,.2f}\n"
                f"Type: {transaction['type'].capitalize()}\n"
                f"Category: {transaction['category']}\n"
                f"Date: {transaction['date']}\n"
            )
    return f"The transaction with ID {transaction_id} is not found."


def field_to_edit() -> str:
    editable_fields = ["description", "amount", "type", "category", "date"]
    while True:
        field = input("Which field would you like to edit?: ").strip().lower()
        if field not in editable_fields:
            print("Enter a valid field.")
            continue
        return field


def edit_transaction(transaction_id: int, transactions):
    for transaction in transactions:
        if transaction_id == transaction["id"]:
            field = field_to_edit()
            match field:
                case "description":
                    transaction[field] = get_description()
                case "amount":
                    transaction[field] = get_amount()
                case "type":
                    transaction[field] = get_type()
                case "category":
                    transaction[field] = get_category()
                case "date":
                    transaction[field] = get_date()
            print(f"Transaction #{transaction_id} successfully updated.")
            return
    print(f"The transaction with ID {transaction_id} is not found.")


def delete_transaction(transaction_id: int, transactions):
    for transaction in transactions:
        if transaction_id == transaction["id"]:
            transactions.remove(transaction)
            print(f"Transaction #{transaction_id} has been removed.")
            return
    print(f"The transaction with ID {transaction_id} is not found.")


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
        display_menu()
        option = input("Select an option: ").strip()

        if option in ("2", "3", "4", "5"):
            if not has_transactions(transactions):
                input("\nPress Enter to return to the menu...")
                continue

        if option in ("3", "4", "5"):
            transaction_id = get_transaction_id(option, transactions)
            if transaction_id is None:
                input("\nPress Enter to return to the menu...")
                continue

        match option:
            case "1":
                transactions.append(add_transaction(next_id))
                print(f"\nTransaction #{next_id} successfully added.")
                next_id += 1
            case "2":
                view_transactions(transactions)
            case "3":
                print("\n")
                print(search_transactions(transaction_id, transactions))
            case "4":
                edit_transaction(transaction_id, transactions)
            case "5":
                delete_transaction(transaction_id, transactions)
            case "0":
                print("Thanks for using PyLedger.")
                sys.exit(0)
            case _:
                print("Invalid option. Please select 1-5 or 0 to exit.")

        input("\nPress Enter to return to the menu...")

if __name__ == "__main__":
    main()