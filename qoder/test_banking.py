import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the banking system
from banking_app import BankingSystem, BankAccount

def test_banking_system():
    """Test the banking system functionality"""
    print("Testing Banking System...")
    
    # Create banking system
    bank_system = BankingSystem()
    
    # Test user registration
    print("\n1. Testing user registration...")
    account_number = bank_system.register_user("John Doe", 1000.00)
    if account_number is None:
        print("Failed to register user")
        return False
    print(f"Registered user with account number: {account_number}")
    
    # Test account retrieval
    print("\n2. Testing account retrieval...")
    account = bank_system.get_account(account_number)
    if account:
        print(f"Account holder: {account.account_holder_name}")
        print(f"Account balance: ${account.get_balance():.2f}")
    else:
        print("Failed to retrieve account")
        return False
    
    # Test deposit
    print("\n3. Testing deposit...")
    if account.deposit(500.00):
        print(f"Deposit successful. New balance: ${account.get_balance():.2f}")
    else:
        print("Deposit failed")
        return False
    
    # Test withdrawal
    print("\n4. Testing withdrawal...")
    if account.withdraw(200.00):
        print(f"Withdrawal successful. New balance: ${account.get_balance():.2f}")
    else:
        print("Withdrawal failed")
        return False
    
    # Test inter-bank transfer
    print("\n5. Testing inter-bank transfer...")
    success = bank_system.transfer_to_other_bank(
        from_account_number=account_number,  # type: ignore
        to_bank="Chase",
        to_account_number="1234567890",
        amount=300.00
    )
    
    if success:
        print(f"Transfer successful. New balance: ${account.get_balance():.2f}")
    else:
        print("Transfer failed")
        return False
    
    # Test transaction history
    print("\n6. Testing transaction history...")
    print(f"Number of transactions: {len(account.transaction_history)}")
    for transaction in account.transaction_history:
        print(f"- {transaction['type']}: ${transaction['amount']:.2f}")
    
    print("\nAll tests passed!")
    return True

if __name__ == "__main__":
    test_banking_system()