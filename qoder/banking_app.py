"""
Live Banking Application with Unique Account Numbers and Inter-Bank Transfer Capabilities
"""

import random
import string
from datetime import datetime
from typing import Dict, List, Optional


class BankAccount:
    """Represents a bank account with unique account number and balance"""
    
    def __init__(self, account_holder_name: str, initial_balance: float = 0.0):
        self.account_number = self._generate_unique_account_number()
        self.account_holder_name = account_holder_name
        self.balance = initial_balance
        self.transaction_history: List[Dict] = []
        self.created_at = datetime.now()
        
    def _generate_unique_account_number(self) -> str:
        """Generate a unique 10-digit account number"""
        # In a real application, this would check against a database to ensure uniqueness
        return ''.join(random.choices(string.digits, k=10))
    
    def deposit(self, amount: float) -> bool:
        """Deposit money into the account"""
        if amount <= 0:
            return False
        
        self.balance += amount
        self._record_transaction("deposit", amount)
        return True
    
    def withdraw(self, amount: float) -> bool:
        """Withdraw money from the account"""
        if amount <= 0 or amount > self.balance:
            return False
        
        self.balance -= amount
        self._record_transaction("withdrawal", amount)
        return True
    
    def get_balance(self) -> float:
        """Return current account balance"""
        return self.balance
    
    def _record_transaction(self, transaction_type: str, amount: float):
        """Record a transaction in the history"""
        transaction = {
            "type": transaction_type,
            "amount": amount,
            "timestamp": datetime.now(),
            "balance_after": self.balance
        }
        self.transaction_history.append(transaction)


class BankingSystem:
    """Main banking system that manages accounts and transfers"""
    
    def __init__(self):
        self.accounts: Dict[str, BankAccount] = {}
        self.registered_banks: List[str] = ["Bank of America", "Chase", "Wells Fargo", "CitiBank"]
    
    def register_user(self, name: str, initial_deposit: float = 0.0) -> str:
        """Register a new user and create a savings account"""
        account = BankAccount(name, initial_deposit)
        self.accounts[account.account_number] = account
        return account.account_number
    
    def get_account(self, account_number: str) -> Optional[BankAccount]:
        """Retrieve account by account number"""
        return self.accounts.get(account_number)
    
    def transfer_to_other_bank(self, from_account_number: str, to_bank: str, 
                              to_account_number: str, amount: float) -> bool:
        """Transfer money from user's account to another bank"""
        # Validate source account exists
        from_account = self.get_account(from_account_number)
        if not from_account:
            print(f"Source account {from_account_number} not found.")
            return False
        
        # Validate destination bank
        if to_bank not in self.registered_banks:
            print(f"Destination bank {to_bank} is not supported.")
            return False
        
        # Check sufficient funds
        if amount <= 0 or amount > from_account.get_balance():
            print("Invalid transfer amount or insufficient funds.")
            return False
        
        # Process withdrawal from source account
        if from_account.withdraw(amount):
            # In a real system, this would connect to external banking APIs
            print(f"Transfer of ${amount:.2f} to {to_bank} account {to_account_number} successful!")
            print("Note: In a real banking system, this would connect to external banking networks.")
            return True
        else:
            print("Transfer failed.")
            return False
    
    def list_supported_banks(self) -> List[str]:
        """List all supported banks for transfers"""
        return self.registered_banks


def main():
    """Main function to demonstrate the banking application"""
    # Initialize the banking system
    bank_system = BankingSystem()
    
    print("=== Live Banking Application ===")
    print("Welcome to our banking service!\n")
    
    # Register some sample users
    print("Registering sample users...")
    alice_account = bank_system.register_user("Alice Johnson", 1500.00)
    bob_account = bank_system.register_user("Bob Smith", 2500.75)
    
    print(f"Alice's account number: {alice_account}")
    print(f"Bob's account number: {bob_account}\n")
    
    # Display account balances
    alice = bank_system.get_account(alice_account)
    bob = bank_system.get_account(bob_account)
    
    if alice and bob:
        print(f"Alice's balance: ${alice.get_balance():.2f}")
        print(f"Bob's balance: ${bob.get_balance():.2f}\n")
    
    # Demonstrate inter-bank transfer
    print("Supported banks for transfers:")
    for i, bank in enumerate(bank_system.list_supported_banks(), 1):
        print(f"{i}. {bank}")
    print()
    
    # Alice transfers money to an external bank
    print("Performing inter-bank transfer...")
    success = bank_system.transfer_to_other_bank(
        from_account_number=alice_account,
        to_bank="Chase",
        to_account_number="1234567890",
        amount=500.00
    )
    
    if success and alice:
        print(f"Alice's new balance: ${alice.get_balance():.2f}\n")
    
    # Show transaction history
    if alice:
        print("Alice's transaction history:")
        for transaction in alice.transaction_history:
            print(f"- {transaction['type'].capitalize()}: ${transaction['amount']:.2f} "
                  f"at {transaction['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()