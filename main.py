import sys
import json
import os
from models.transaction import Transaction
from services.ledger import Ledger
from decimal import Decimal, InvalidOperation

def get_transaction_id(option: str, transactions: list[Transaction]) -> int | None:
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
            transaction_id == transaction.transaction_id
            for transaction in transactions
        ):
            print(f"Transaction #{transaction_id} was not found.")
            continue

        return transaction_id

def get_new_value(field: str) -> str | Decimal:
    match field:
        case "description":
            return get_description()
        case "amount":
            return get_amount()
        case "type":
            return get_type()
        case "category":
            return get_category()
        case "date":
            return get_date()
        case _:
            raise ValueError("Invalid field.")


def get_string(key: str) -> str:
    while True:
        try:
            value = input(f"{key.capitalize()}: ")
            return Transaction.validate_string(value, key.capitalize())
        except ValueError as error:
            print(f"{error} Please try again.")


def get_description() -> str:
    return get_string("description")


def get_category() -> str:
    return get_string("category")


def get_amount() -> Decimal:
    while True:
        try:
            amount = Decimal(input("Enter amount (JMD): "))
            return Transaction.validate_amount(amount)
        except InvalidOperation:
            print("Please enter a valid number.")
        except ValueError as error:
            print(f"{error} Please try again.")


def get_type() -> str:
    while True:
        try:
            value = input("Type (Income or expense): ")
            return Transaction.validate_type(value)
        except ValueError as error:
            print(f"{error} Please try again.")


def get_date() -> str:
    while True:
        try:
            value = input("Enter the date of transaction (YYYY-MM-DD): ")
            return Transaction.validate_date(value)
        except ValueError as error:
            print(f"{error} Please try again.")

def view_transactions(transactions: list[Transaction]) -> None:
    print("\n========== ALL TRANSACTIONS ==========\n")
    for transaction in transactions:
        print(transaction)
        print("-" * 40)
    print(f"The total number of transactions is {len(transactions)}.")

def field_to_edit() -> str:
    editable_fields = ["description", "amount", "type", "category", "date"]
    while True:
        field = input("Which field would you like to edit?: ").strip().lower()
        if field not in editable_fields:
            print("Enter a valid field.")
            continue
        return field

def save_transactions(transactions: list[Transaction], next_id: int) -> None:
    filename = "transactions.json"
    temp_filename = "transactions.tmp"
    trans = []

    for transaction in transactions:
        t = transaction.to_dict()
        trans.append(t)

    data = {"next_id": next_id, "transactions": trans}

    try:
        with open(temp_filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
        os.replace(temp_filename, filename)
    except OSError as error:
        sys.exit(f"Unable to save transactions: {error}. Changes were not saved.")


def load_transactions() -> dict:
    filename = "transactions.json"
    transactions = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return {"next_id": 1, "transactions": []}
    except (json.JSONDecodeError, UnicodeError):
        sys.exit("The transactions file is empty or corrupted. Original file preserved.")
    except OSError as error:
        sys.exit(f"Unable to read transactions: {error}")

    try:
        validate_saved_data(data)
        for transaction in data["transactions"]:
            transactions.append(
                Transaction(
                    transaction["id"],
                    transaction["description"],
                    Decimal(transaction["amount"]),
                    transaction["type"],
                    transaction["category"],
                    transaction["date"]
                )
            )
        data['transactions'] = transactions
    except (KeyError, TypeError, ValueError, InvalidOperation) as error:
        sys.exit(f"Invalid saved transaction data: {error}. Original file preserved.")

    return data

def validate_saved_data(data: dict) -> None:
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")

    next_id = data["next_id"]
    transactions = data["transactions"]
    if type(next_id) is not int or next_id < 1:
        raise ValueError("next_id must be a positive integer")
    if not isinstance(transactions, list):
        raise ValueError("transactions must be a list")

    seen_ids = set()
    for transaction in transactions:
        if not isinstance(transaction, dict):
            raise ValueError("Each transaction must be a dictionary")

        transaction_id = transaction["id"]
        if type(transaction_id) is not int or not 0 < transaction_id < next_id:
            raise ValueError("Invalid transaction ID or next_id")
        if transaction_id in seen_ids:
            raise ValueError("Duplicate transaction ID")
        seen_ids.add(transaction_id)

        if not isinstance(transaction["amount"], str):
            raise ValueError("Saved amount must be a string")


def display_menu() -> None:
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


def main() -> None:
    data = load_transactions()
    ledger = Ledger(
         next_id=data["next_id"],
         transactions=data["transactions"]
    )

    while True:
        display_menu()
        option = input("Select an option: ").strip()

        if option in ("2", "3", "4", "5"):
            if not ledger.has_transactions():
                print("No transactions available.")
                input("\nPress Enter to return to the menu...")
                continue

        transaction_id = None
        if option in ("3", "4", "5"):
            transaction_id = get_transaction_id(option, ledger.get_transactions())
            if transaction_id is None:
                input("\nPress Enter to return to the menu...")
                continue

        match option:
            case "1":
                transaction = ledger.add_transaction(
                    get_description(),
                    get_amount(),
                    get_type(),
                    get_category(),
                    get_date()
                )
                save_transactions(ledger.get_transactions(), ledger.next_id)
                print(f"\nTransaction #{transaction.transaction_id} successfully added.")
            case "2":
                view_transactions(ledger.get_transactions())
            case "3":
                if transaction_id is None:
                    continue
                print("\n")
                result = ledger.search_transactions(transaction_id)
                if result is None:
                    print(f"Transaction with id {transaction_id} is not found.")
                else:
                    print("-" * 40)
                    print(result)

            case "4":
                if transaction_id is None:
                    continue
                field = field_to_edit()
                value = get_new_value(field)
                if ledger.edit_transaction(transaction_id, field, value):
                    save_transactions(ledger.get_transactions(), ledger.next_id)
                    print(f"Transaction #{transaction_id} successfully updated.")
                else:
                    print(f"Unable to update transaction #{transaction_id}.")
            case "5":
                if transaction_id is None:
                    continue
                if ledger.delete_transaction(transaction_id):
                    save_transactions(ledger.get_transactions(), ledger.next_id)
                    print(f"Transaction #{transaction_id} has been removed.")
                else:
                    print(f"Transaction #{transaction_id} was not found.")
            case "0":
                print("Thanks for using PyLedger.")
                sys.exit(0)
            case _:
                print("Invalid option. Please select 1-5 or 0 to exit.")

        input("\nPress Enter to return to the menu...")


if __name__ == "__main__":
    main()