from models.transaction import Transaction
from decimal import Decimal, InvalidOperation
class Ledger:
     def __init__(self, transactions: list[Transaction], next_id: int):
        self.transactions = transactions
        self.next_id = next_id
        
     def has_transactions(self) -> bool:
        if not self.transactions:
            return False
        return True
     def get_transactions(self):
         return self.transactions.copy()
     
     def add_transaction(self,description: str,amount: Decimal, transaction_type: str, category: str,date: str) -> Transaction:
        transaction = Transaction(
            self.next_id,
            description,
            amount,
            transaction_type,
            category,
            date
        )
        self.transactions.append(transaction)
        self.next_id += 1
        return transaction
    
     def search_transactions(self, transaction_id: int)-> Transaction | None: 
        for transaction in self.transactions:
            if transaction_id == transaction.transaction_id:
                return transaction
        return None
     def edit_transaction( self,transaction_id: int,field: str,new_value: str | Decimal) -> bool:
        transaction = self.search_transactions(transaction_id)
        if transaction is None:
            return False
        match field:
            case "description":
                transaction.description = new_value
            case "amount":
                transaction.amount = new_value
            case "type":
                transaction.transaction_type = new_value
            case "category":
                transaction.category = new_value
            case "date":
                transaction.date = new_value
            case _:
                return False
        return True
     def delete_transaction(self, transaction_id: int) -> bool:
        transaction = self.search_transactions(transaction_id)

        if transaction is None:
            return False

        self.transactions.remove(transaction)
        return True
