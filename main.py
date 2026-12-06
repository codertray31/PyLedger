import sys
import os
import subprocess
import re
from decimal import Decimal, InvalidOperation
from datetime import date

def clear_screen():
    if os.name == 'nt':
        subprocess.run(['cmd', '/c', 'cls'])
    else:
        subprocess.run(['clear'])
def get_string(key):
     while True:
            string = input(f"{key.capitalize()}: ").strip()
            if string == "":
                print(f"{key.capitalize()} cannot be empty: ")
                continue
            return string
def get_date():
    while True:
        d = re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", input("Enter the date of transaction: "))
        if d is None:
            print("Date must follow the format YYYY-MM-DD.")
            continue
        try:
            transaction_date = date.fromisoformat(d.group())
            return str(transaction_date)
        except ValueError:
            print("This date is not on the calendar. Please try again.")  
    
def add_transaction():
    transaction = {}
    error_message =   """
                                    Invalid amount. The amount must meet the following criteria:
                                    - Must be a valid, finite number.
                                    - Must be greater than zero.
                                    - Must contain no more than two decimal places.
                                    Please try again.
                                    \n\n
                                    """
    print("========== ADD TRANSACTION ==========\n\n\n")
    transaction['description'] = get_string('description')
    while True:
        try:
            amount = Decimal(input("Enter amount: "))
            if not amount.is_finite() or amount <= 0 or  amount.as_tuple().exponent < -2:
                print(error_message)
                continue
            transaction['amount'] = amount
            break
        except InvalidOperation:
            print(error_message)
    choices = ['income', 'expense']
    while True:
        type_ = input("Type (Income or expense): ").strip().lower()
        if type_ not in choices:
            print("The transaction type should either be income or expense. Please try again")
            continue
        transaction["type"] = type_
        break
    transaction['category'] = get_string('category')
    
def view_transactions():
    print("View transactions selected.")


def search_transactions():
    print("Search transactions selected.")


def edit_transaction():
    print("Edit transaction selected.")

def delete_transaction():
    print("Delete transaction selected.")

def display_menu():
     print("\n\n========== PYLEDGER ========== \nPersonal Finance Management System\n\n1. Add Transaction\n2. View transactions\n3. Search transactions\n4. Edit Transactions\n5. Delete Transaction\n0. Exit \n\n")

def main():
    while True:
        clear_screen()
        display_menu()
        option = input("Select an option: ").strip()
        match option:
            case '1':
                add_transaction()
               
            case '2':
                view_transactions()
             
            case '3':
                search_transactions()

            case '4':
                edit_transaction()
              
            case '5':
                delete_transaction()
               
            case '0':
                print("Thanks for using Pyledger.")
                sys.exit()
            case _:
                print("Invalid option. Please select a valid option 1-5 or 0 to exit the program.")
if __name__ == "__main__":
    main()