"""
Interactive Live Banking Application with Unique Account Numbers and Inter-Bank Transfer Capabilities
"""

import random
import string
import hashlib
import json
import os
from datetime import datetime
from typing import Dict, List, Optional


class BankAccount:
    """Represents a bank account with unique account number and balance"""
    
    def __init__(self, account_holder_name: str, initial_balance: float = 0.0, pin: str = ""):
        self.account_number = self._generate_unique_account_number()
        self.account_holder_name = account_holder_name
        self.balance = initial_balance
        self.transaction_history: List[Dict] = []
        self.created_at = datetime.now()
        self.pin_hash = self._hash_pin(pin) if pin else ""
        self.is_frozen = False
        
    def _generate_unique_account_number(self) -> str:
        """Generate a unique 10-digit account number"""
        # In a real application, this would check against a database to ensure uniqueness
        return ''.join(random.choices(string.digits, k=10))
    
    def _hash_pin(self, pin: str) -> str:
        """Hash the PIN for security"""
        return hashlib.sha256(pin.encode()).hexdigest()
    
    def verify_pin(self, pin: str) -> bool:
        """Verify the PIN for account access"""
        if not self.pin_hash:
            return True  # No PIN set
        return self._hash_pin(pin) == self.pin_hash
    
    def set_pin(self, pin: str):
        """Set a new PIN for the account"""
        self.pin_hash = self._hash_pin(pin)
    
    def deposit(self, amount: float) -> bool:
        """Deposit money into the account"""
        if amount <= 0 or self.is_frozen:
            return False
        
        self.balance += amount
        self._record_transaction("deposit", amount)
        return True
    
    def withdraw(self, amount: float, pin: str = "") -> bool:
        """Withdraw money from the account"""
        if amount <= 0 or amount > self.balance or self.is_frozen:
            return False
            
        if pin and not self.verify_pin(pin):
            return False
        
        self.balance -= amount
        self._record_transaction("withdrawal", amount)
        return True
    
    def get_balance(self) -> float:
        """Return current account balance"""
        return self.balance
    
    def freeze_account(self):
        """Freeze the account for security"""
        self.is_frozen = True
    
    def unfreeze_account(self):
        """Unfreeze the account"""
        self.is_frozen = False
    
    def _record_transaction(self, transaction_type: str, amount: float, description: str = ""):
        """Record a transaction in the history"""
        transaction = {
            "type": transaction_type,
            "amount": amount,
            "timestamp": datetime.now(),
            "balance_after": self.balance,
            "description": description
        }
        self.transaction_history.append(transaction)


class BankingSystem:
    """Main banking system that manages accounts and transfers"""
    
    def __init__(self, data_file: str = "bank_data.json"):
        self.accounts: Dict[str, BankAccount] = {}
        self.registered_banks: List[str] = ["Bank of America", "Chase", "Wells Fargo", "CitiBank"]
        self.data_file = data_file
        self.load_data()
    
    def save_data(self):
        """Save account data to file"""
        data = {
            "accounts": {},
            "registered_banks": self.registered_banks
        }
        
        for acc_num, account in self.accounts.items():
            data["accounts"][acc_num] = {
                "account_holder_name": account.account_holder_name,
                "balance": account.balance,
                "transaction_history": account.transaction_history,
                "created_at": account.created_at.isoformat(),
                "pin_hash": account.pin_hash,
                "is_frozen": account.is_frozen
            }
        
        try:
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def load_data(self):
        """Load account data from file"""
        if not os.path.exists(self.data_file):
            return
        
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
            
            self.registered_banks = data.get("registered_banks", self.registered_banks)
            
            for acc_num, acc_data in data.get("accounts", {}).items():
                account = BankAccount(acc_data["account_holder_name"], 0)
                account.account_number = acc_num
                account.balance = acc_data["balance"]
                account.transaction_history = acc_data["transaction_history"]
                account.created_at = datetime.fromisoformat(acc_data["created_at"])
                account.pin_hash = acc_data["pin_hash"]
                account.is_frozen = acc_data["is_frozen"]
                self.accounts[acc_num] = account
                
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def register_user(self, name: str, initial_deposit: float = 0.0, pin: str = "") -> Optional[str]:
        """Register a new user and create a savings account"""
        account = BankAccount(name, initial_deposit, pin)
        self.accounts[account.account_number] = account
        self.save_data()
        return account.account_number
    
    def get_account(self, account_number: str) -> Optional[BankAccount]:
        """Retrieve account by account number"""
        return self.accounts.get(account_number)
    
    def authenticate_user(self, account_number: str, pin: str) -> Optional[BankAccount]:
        """Authenticate user with account number and PIN"""
        account = self.get_account(account_number)
        if account and account.verify_pin(pin):
            return account
        return None
    
    def transfer_to_other_bank(self, from_account_number: str, to_bank: str, 
                              to_account_number: str, amount: float, pin: str = "", 
                              description: str = "") -> bool:
        """Transfer money from user's account to another bank"""
        # Validate source account exists
        from_account = self.get_account(from_account_number)
        if not from_account:
            print(f"Source account {from_account_number} not found.")
            return False
        
        # Check if account is frozen
        if from_account.is_frozen:
            print("Account is frozen. Please contact customer service.")
            return False
        
        # Verify PIN if provided
        if pin and not from_account.verify_pin(pin):
            print("Invalid PIN.")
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
            from_account._record_transaction("inter-bank transfer", amount, 
                                           f"To {to_bank} account {to_account_number}: {description}")
            self.save_data()
            print(f"Transfer of ${amount:.2f} to {to_bank} account {to_account_number} successful!")
            print("DISCLAIMER: This is a simulation. In a real banking system, this would connect to external banking networks.")
            return True
        else:
            print("Transfer failed.")
            return False
    
    def list_supported_banks(self) -> List[str]:
        """List all supported banks for transfers"""
        return self.registered_banks


def display_menu():
    """Display the main menu options"""
    print("\n=== Banking Application Menu ===")
    print("1. Register new account")
    print("2. Check account balance")
    print("3. Deposit funds")
    print("4. Withdraw funds")
    print("5. Transfer to another bank")
    print("6. View transaction history")
    print("7. List supported banks")
    print("8. Exit")
    print("=" * 32)


def get_user_choice() -> str:
    """Get user's menu choice"""
    return input("Enter your choice (1-8): ").strip()


def register_new_account(bank_system: BankingSystem):
    """Handle new account registration"""
    print("\n--- Register New Account ---")
    name = input("Enter your full name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    
    try:
        initial_deposit = float(input("Enter initial deposit amount (optional, press Enter for $0): ") or "0")
        if initial_deposit < 0:
            print("Initial deposit cannot be negative.")
            return
    except ValueError:
        print("Invalid deposit amount.")
        return
    
    pin = input("Set a 4-digit PIN for your account (optional): ").strip()
    if pin and (not pin.isdigit() or len(pin) != 4):
        print("PIN must be a 4-digit number.")
        return
    
    account_number = bank_system.register_user(name, initial_deposit, pin)
    print(f"Account created successfully!")
    print(f"Your account number is: {account_number}")
    if pin:
        print("PIN has been set for your account.")
    print("Please save this information securely for future transactions.")


def check_balance(bank_system: BankingSystem):
    """Check account balance"""
    print("\n--- Check Account Balance ---")
    account_number = input("Enter your account number: ").strip()
    pin = input("Enter your PIN (if set): ").strip()
    
    account = bank_system.authenticate_user(account_number, pin) if pin else bank_system.get_account(account_number)
    
    if account:
        if account.is_frozen:
            print("Account is frozen. Please contact customer service.")
            return
        print(f"Account holder: {account.account_holder_name}")
        print(f"Current balance: ${account.get_balance():.2f}")
    else:
        print("Account not found or invalid PIN. Please check your credentials.")


def deposit_funds(bank_system: BankingSystem):
    """Handle deposit operation"""
    print("\n--- Deposit Funds ---")
    account_number = input("Enter your account number: ").strip()
    account = bank_system.get_account(account_number)
    
    if not account:
        print("Account not found. Please check your account number.")
        return
    
    if account.is_frozen:
        print("Account is frozen. Please contact customer service.")
        return
    
    try:
        amount = float(input("Enter deposit amount: $"))
        if amount <= 0:
            print("Deposit amount must be positive.")
            return
    except ValueError:
        print("Invalid amount.")
        return
    
    if account.deposit(amount):
        bank_system.save_data()
        print(f"Deposit of ${amount:.2f} successful!")
        print(f"New balance: ${account.get_balance():.2f}")
    else:
        print("Deposit failed.")


def withdraw_funds(bank_system: BankingSystem):
    """Handle withdrawal operation"""
    print("\n--- Withdraw Funds ---")
    account_number = input("Enter your account number: ").strip()
    pin = input("Enter your PIN: ").strip()
    
    account = bank_system.authenticate_user(account_number, pin)
    
    if not account:
        print("Account not found or invalid PIN.")
        return
    
    if account.is_frozen:
        print("Account is frozen. Please contact customer service.")
        return
    
    try:
        amount = float(input("Enter withdrawal amount: $"))
        if amount <= 0:
            print("Withdrawal amount must be positive.")
            return
    except ValueError:
        print("Invalid amount.")
        return
    
    if account.withdraw(amount, pin):
        bank_system.save_data()
        print(f"Withdrawal of ${amount:.2f} successful!")
        print(f"New balance: ${account.get_balance():.2f}")
    else:
        print("Withdrawal failed. Insufficient funds or invalid amount.")


def transfer_to_other_bank(bank_system: BankingSystem):
    """Handle inter-bank transfer"""
    print("\n--- Transfer to Another Bank ---")
    account_number = input("Enter your account number: ").strip()
    pin = input("Enter your PIN: ").strip()
    
    account = bank_system.authenticate_user(account_number, pin)
    
    if not account:
        print("Account not found or invalid PIN.")
        return
    
    if account.is_frozen:
        print("Account is frozen. Please contact customer service.")
        return
    
    print("Supported banks:")
    for i, bank in enumerate(bank_system.list_supported_banks(), 1):
        print(f"{i}. {bank}")
    
    try:
        bank_choice = int(input("Select destination bank (enter number): "))
        banks = bank_system.list_supported_banks()
        if 1 <= bank_choice <= len(banks):
            to_bank = banks[bank_choice - 1]
        else:
            print("Invalid bank selection.")
            return
    except ValueError:
        print("Invalid selection.")
        return
    
    to_account_number = input("Enter destination account number: ").strip()
    if not to_account_number:
        print("Destination account number cannot be empty.")
        return
    
    description = input("Enter transfer description (optional): ").strip()
    
    try:
        amount = float(input("Enter transfer amount: $"))
        if amount <= 0:
            print("Transfer amount must be positive.")
            return
    except ValueError:
        print("Invalid amount.")
        return
    
    if bank_system.transfer_to_other_bank(account_number, to_bank, to_account_number, amount, pin, description):
        print(f"New balance: ${account.get_balance():.2f}")


def view_transaction_history(bank_system: BankingSystem):
    """View transaction history"""
    print("\n--- Transaction History ---")
    account_number = input("Enter your account number: ").strip()
    pin = input("Enter your PIN: ").strip()
    
    account = bank_system.authenticate_user(account_number, pin)
    
    if not account:
        print("Account not found or invalid PIN.")
        return
    
    if account.is_frozen:
        print("Account is frozen. Please contact customer service.")
        return
    
    if not account.transaction_history:
        print("No transactions found.")
        return
    
    print(f"Transaction history for {account.account_holder_name}:")
    for transaction in account.transaction_history:
        timestamp = transaction['timestamp']
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        print(f"- {transaction['type'].capitalize()}: ${transaction['amount']:.2f} "
              f"at {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        if transaction.get('description'):
            print(f"  Description: {transaction['description']}")


def list_supported_banks(bank_system: BankingSystem):
    """List all supported banks"""
    print("\n--- Supported Banks ---")
    print("You can transfer money to accounts in the following banks:")
    for i, bank in enumerate(bank_system.list_supported_banks(), 1):
        print(f"{i}. {bank}")


def main():
    """Main interactive banking application"""
    bank_system = BankingSystem()
    
    print("Welcome to the Secure Banking Application!")
    print("This application allows you to manage your savings account and transfer money to other banks.")
    print("NOTE: This is a simulation for educational purposes. It cannot process real money transfers.")
    
    while True:
        display_menu()
        choice = get_user_choice()
        
        if choice == "1":
            register_new_account(bank_system)
        elif choice == "2":
            check_balance(bank_system)
        elif choice == "3":
            deposit_funds(bank_system)
        elif choice == "4":
            withdraw_funds(bank_system)
        elif choice == "5":
            transfer_to_other_bank(bank_system)
        elif choice == "6":
            view_transaction_history(bank_system)
        elif choice == "7":
            list_supported_banks(bank_system)
        elif choice == "8":
            print("Thank you for using our banking application. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 8.")


if __name__ == "__main__":
    main()