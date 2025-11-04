"""
Example usage of the banking application demonstrating all core features
"""

from banking_app import BankingSystem
from typing import Optional

def demonstrate_banking_features():
    """Demonstrate all core banking features"""
    print("=== Banking Application Feature Demonstration ===\n")
    
    # Initialize the banking system
    bank_system = BankingSystem()
    
    print("1. USER REGISTRATION")
    print("-" * 20)
    
    # Register multiple users
    alice_account_num = bank_system.register_user("Alice Johnson", 1500.00)
    bob_account_num = bank_system.register_user("Bob Smith", 2500.75)
    charlie_account_num = bank_system.register_user("Charlie Brown", 1000.50)
    
    print(f"Alice's account number: {alice_account_num}")
    print(f"Bob's account number: {bob_account_num}")
    print(f"Charlie's account number: {charlie_account_num}\n")
    
    # Retrieve accounts (with proper None checking)
    alice_account_opt = bank_system.get_account(alice_account_num)
    bob_account_opt = bank_system.get_account(bob_account_num)
    charlie_account_opt = bank_system.get_account(charlie_account_num)
    
    # Verify accounts were retrieved successfully
    if not all([alice_account_opt, bob_account_opt, charlie_account_opt]):
        print("Error: Failed to retrieve one or more accounts")
        return
    
    # Since we've verified they're not None, we can safely assign them
    # (This is a workaround for type checking)
    alice_account = alice_account_opt
    bob_account = bob_account_opt
    charlie_account = charlie_account_opt
    
    # Assert that these are not None to satisfy type checker
    assert alice_account is not None
    assert bob_account is not None
    assert charlie_account is not None
    
    print("2. ACCOUNT BALANCES")
    print("-" * 20)
    print(f"Alice's balance: ${alice_account.get_balance():.2f}")
    print(f"Bob's balance: ${bob_account.get_balance():.2f}")
    print(f"Charlie's balance: ${charlie_account.get_balance():.2f}\n")
    
    print("3. DEPOSIT OPERATIONS")
    print("-" * 20)
    
    # Alice deposits money
    if alice_account.deposit(250.00):
        print(f"Alice deposited $250.00")
        print(f"Alice's new balance: ${alice_account.get_balance():.2f}\n")
    
    print("4. WITHDRAWAL OPERATIONS")
    print("-" * 20)
    
    # Bob withdraws money
    if bob_account.withdraw(300.75):
        print(f"Bob withdrew $300.75")
        print(f"Bob's new balance: ${bob_account.get_balance():.2f}\n")
    
    print("5. INTER-BANK TRANSFERS")
    print("-" * 20)
    
    # Show supported banks
    print("Supported banks for transfers:")
    for i, bank in enumerate(bank_system.list_supported_banks(), 1):
        print(f"  {i}. {bank}")
    print()
    
    # Alice transfers money to an external bank
    print("Alice transferring $500.00 to Chase account 9876543210:")
    success = bank_system.transfer_to_other_bank(
        from_account_number=alice_account_num,
        to_bank="Chase",
        to_account_number="9876543210",
        amount=500.00
    )
    
    if success:
        print(f"Alice's new balance: ${alice_account.get_balance():.2f}\n")
    
    # Charlie tries to transfer more than his balance (should fail)
    print("Charlie attempting to transfer $1500.00 (more than balance):")
    success = bank_system.transfer_to_other_bank(
        from_account_number=charlie_account_num,
        to_bank="Bank of America",
        to_account_number="1111111111",
        amount=1500.00
    )
    
    if not success:
        print(f"Transfer failed as expected.")
        print(f"Charlie's balance remains: ${charlie_account.get_balance():.2f}\n")
    
    print("6. TRANSACTION HISTORY")
    print("-" * 20)
    
    # Show Alice's transaction history
    print("Alice's transaction history:")
    if alice_account.transaction_history:
        for transaction in alice_account.transaction_history:
            print(f"  {transaction['timestamp'].strftime('%Y-%m-%d %H:%M:%S')} - "
                  f"{transaction['type'].capitalize()}: ${transaction['amount']:.2f} "
                  f"(Balance: ${transaction['balance_after']:.2f})")
    else:
        print("  No transactions found.")
    
    print("\n" + "=" * 50)
    print("Demonstration complete!")
    print("=" * 50)

if __name__ == "__main__":
    demonstrate_banking_features()