import sys
def add_transaction():
    print("Add transaction selected.")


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