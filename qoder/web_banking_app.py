"""
Web-based Banking Application with Flask
Enhanced with email verification and KYC simulation
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mail import Mail, Message
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange
import random
import string
import hashlib
import json
import os
import secrets
from datetime import datetime
from typing import Dict, List, Optional


class EmailVerificationToken:
    """Handles email verification tokens"""
    
    def __init__(self):
        self.tokens: Dict[str, Dict] = {}  # token -> {email, timestamp, verified}
    
    def generate_token(self, email: str) -> str:
        """Generate a verification token for an email"""
        token = secrets.token_urlsafe(32)
        self.tokens[token] = {
            "email": email,
            "timestamp": datetime.now(),
            "verified": False
        }
        return token
    
    def verify_token(self, token: str) -> Optional[str]:
        """Verify a token and return the associated email"""
        if token in self.tokens:
            token_data = self.tokens[token]
            # Check if token is not expired (24 hours)
            if (datetime.now() - token_data["timestamp"]).days < 1:
                token_data["verified"] = True
                return token_data["email"]
        return None


class KYCApplication:
    """Simulates KYC application process"""
    
    def __init__(self, user_id: str, full_name: str, email: str):
        self.user_id = user_id
        self.full_name = full_name
        self.email = email
        self.status = "pending"  # pending, approved, rejected
        self.submitted_at = datetime.now()
        self.documents = []
        self.notes = ""


class BankAccount:
    """Represents a bank account with unique account number and balance"""
    
    def __init__(self, account_holder_name: str, email: str, initial_balance: float = 0.0, pin: str = ""):
        self.account_number = self._generate_unique_account_number()
        self.account_holder_name = account_holder_name
        self.email = email
        self.balance = initial_balance
        self.transaction_history: List[Dict] = []
        self.created_at = datetime.now()
        self.pin_hash = self._hash_pin(pin) if pin else ""
        self.is_frozen = False
        self.is_email_verified = False
        self.kyc_status = "not_submitted"  # not_submitted, pending, approved, rejected
        self.kyc_application = None
        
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
    
    def withdraw(self, amount: float) -> bool:
        """Withdraw money from the account"""
        if amount <= 0 or amount > self.balance or self.is_frozen:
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
    
    def submit_kyc_application(self, full_name: str, email: str):
        """Submit a KYC application"""
        self.kyc_application = KYCApplication(self.account_number, full_name, email)
        self.kyc_status = "pending"
        return self.kyc_application
    
    def _record_transaction(self, transaction_type: str, amount: float, description: str = ""):
        """Record a transaction in the history"""
        transaction = {
            "type": transaction_type,
            "amount": amount,
            "timestamp": datetime.now().isoformat(),
            "balance_after": self.balance,
            "description": description
        }
        self.transaction_history.append(transaction)


class BankingSystem:
    """Main banking system that manages accounts and transfers"""
    
    def __init__(self, data_file: str = "web_bank_data.json"):
        self.accounts: Dict[str, BankAccount] = {}
        self.registered_banks: List[str] = ["Bank of America", "Chase", "Wells Fargo", "CitiBank"]
        self.data_file = data_file
        self.email_tokens = EmailVerificationToken()
        self.load_data()
    
    def save_data(self):
        """Save account data to file"""
        data = {
            "accounts": {},
            "registered_banks": self.registered_banks,
            "email_tokens": {}  # In a real app, this would be stored in a database
        }
        
        for acc_num, account in self.accounts.items():
            data["accounts"][acc_num] = {
                "account_holder_name": account.account_holder_name,
                "email": account.email,
                "balance": account.balance,
                "transaction_history": account.transaction_history,
                "created_at": account.created_at.isoformat(),
                "pin_hash": account.pin_hash,
                "is_frozen": account.is_frozen,
                "is_email_verified": account.is_email_verified,
                "kyc_status": account.kyc_status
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
                account = BankAccount(acc_data["account_holder_name"], acc_data["email"], 0)
                account.account_number = acc_num
                account.balance = acc_data["balance"]
                account.transaction_history = acc_data["transaction_history"]
                account.created_at = datetime.fromisoformat(acc_data["created_at"])
                account.pin_hash = acc_data["pin_hash"]
                account.is_frozen = acc_data["is_frozen"]
                account.is_email_verified = acc_data.get("is_email_verified", False)
                account.kyc_status = acc_data.get("kyc_status", "not_submitted")
                self.accounts[acc_num] = account
                
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def register_user(self, name: str, email: str, initial_deposit: float = 0.0, pin: str = "") -> Optional[str]:
        """Register a new user and create a savings account"""
        account = BankAccount(name, email, initial_deposit, pin)
        self.accounts[account.account_number] = account
        self.save_data()
        return account.account_number
    
    def get_account(self, account_number: str) -> Optional[BankAccount]:
        """Retrieve account by account number"""
        return self.accounts.get(account_number)
    
    def get_account_by_email(self, email: str) -> Optional[BankAccount]:
        """Retrieve account by email"""
        for account in self.accounts.values():
            if account.email == email:
                return account
        return None
    
    def authenticate_user(self, account_number: str, pin: str) -> Optional[BankAccount]:
        """Authenticate user with account number and PIN"""
        account = self.get_account(account_number)
        if account and account.verify_pin(pin):
            return account
        return None
    
    def transfer_to_other_bank(self, from_account_number: str, to_bank: str, 
                              to_account_number: str, amount: float, 
                              description: str = "") -> bool:
        """Transfer money from user's account to another bank"""
        # Validate source account exists
        from_account = self.get_account(from_account_number)
        if not from_account:
            return False
        
        # Check if account is frozen
        if from_account.is_frozen:
            return False
        
        # Validate destination bank
        if to_bank not in self.registered_banks:
            return False
        
        # Check sufficient funds
        if amount <= 0 or amount > from_account.get_balance():
            return False
        
        # Process withdrawal from source account
        if from_account.withdraw(amount):
            # In a real system, this would connect to external banking APIs
            from_account._record_transaction("inter-bank transfer", amount, 
                                           f"To {to_bank} account {to_account_number}: {description}")
            self.save_data()
            return True
        else:
            return False
    
    def list_supported_banks(self) -> List[str]:
        """List all supported banks for transfers"""
        return self.registered_banks


# Forms for WTForms
class RegistrationForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    initial_deposit = FloatField('Initial Deposit ($)', validators=[NumberRange(min=0)], default=0)
    pin = StringField('4-Digit PIN', validators=[Length(min=4, max=4)])


class LoginForm(FlaskForm):
    account_number = StringField('Account Number', validators=[DataRequired()])
    pin = PasswordField('PIN', validators=[DataRequired()])


class TransferForm(FlaskForm):
    to_bank = SelectField('Destination Bank', validators=[DataRequired()])
    to_account_number = StringField('Destination Account Number', validators=[DataRequired()])
    amount = FloatField('Transfer Amount ($)', validators=[DataRequired(), NumberRange(min=0.01)])
    description = TextAreaField('Description')


# Initialize Flask app and banking system
app = Flask(__name__)
app.secret_key = "your-secret-key-here"  # In production, use a secure secret key

# Email configuration (in production, use real email service)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your-email@gmail.com'
app.config['MAIL_PASSWORD'] = 'your-password'
app.config['MAIL_DEFAULT_SENDER'] = 'your-email@gmail.com'

mail = Mail(app)

# Global banking system instance
banking_system = BankingSystem()


@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register a new account"""
    form = RegistrationForm()
    if form.validate_on_submit():
        name = form.name.data
        email = form.email.data
        initial_deposit = form.initial_deposit.data or 0
        pin = form.pin.data
        
        # Check if email already exists
        if banking_system.get_account_by_email(email):
            flash('An account with this email already exists!', 'error')
            return render_template('register.html', form=form)
        
        if initial_deposit < 0:
            flash('Initial deposit cannot be negative!', 'error')
            return render_template('register.html', form=form)
        
        if pin and (not pin.isdigit() or len(pin) != 4):
            flash('PIN must be a 4-digit number!', 'error')
            return render_template('register.html', form=form)
        
        account_number = banking_system.register_user(name, email, initial_deposit, pin)
        
        # Generate email verification token
        token = banking_system.email_tokens.generate_token(email)
        
        # In a real app, send actual email
        # For simulation, we'll just show the token
        flash(f'Account created successfully! Your account number is: {account_number}. '
              f'Please verify your email. Verification token: {token}', 'success')
        return redirect(url_for('verify_email'))
    
    return render_template('register.html', form=form)


@app.route('/verify_email', methods=['GET', 'POST'])
def verify_email():
    """Email verification page"""
    if request.method == 'POST':
        token = request.form.get('token')
        if token:
            email = banking_system.email_tokens.verify_token(token)
            if email:
                account = banking_system.get_account_by_email(email)
                if account:
                    account.is_email_verified = True
                    banking_system.save_data()
                    flash('Email verified successfully!', 'success')
                    return redirect(url_for('login'))
                else:
                    flash('Account not found!', 'error')
            else:
                flash('Invalid or expired verification token!', 'error')
        else:
            flash('Please enter a verification token!', 'error')
    
    return render_template('verify_email.html')


@app.route('/kyc', methods=['GET', 'POST'])
def kyc_application():
    """KYC application page"""
    if 'account_number' not in session:
        return redirect(url_for('login'))
    
    account = banking_system.get_account(session['account_number'])
    if not account:
        return redirect(url_for('login'))
    
    if account.is_frozen:
        flash('Account is frozen. Please contact customer service.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        # In a real app, this would collect document uploads and personal information
        # For simulation, we'll just approve automatically
        account.kyc_status = "approved"
        account.kyc_application = KYCApplication(account.account_number, account.account_holder_name, account.email)
        banking_system.save_data()
        flash('KYC application submitted and approved!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('kyc.html', account=account)


@app.route('/dashboard')
def dashboard():
    """User dashboard"""
    if 'account_number' not in session:
        return redirect(url_for('login'))
    
    account = banking_system.get_account(session['account_number'])
    if not account:
        return redirect(url_for('login'))
    
    if account.is_frozen:
        flash('Account is frozen. Please contact customer service.', 'error')
        return redirect(url_for('login'))
    
    # Check if email is verified
    if not account.is_email_verified:
        flash('Please verify your email address to access all features.', 'warning')
    
    # Check KYC status
    if account.kyc_status == "not_submitted":
        flash('Please complete your KYC verification to unlock all features.', 'warning')
    
    return render_template('dashboard.html', account=account)


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login to account"""
    form = LoginForm()
    if form.validate_on_submit():
        account_number = form.account_number.data
        pin = form.pin.data
        account = banking_system.authenticate_user(account_number, pin)
        
        if account:
            if account.is_frozen:
                flash('Account is frozen. Please contact customer service.', 'error')
                return render_template('login.html', form=form)
            session['account_number'] = account_number
            return redirect(url_for('dashboard'))
        else:
            flash('Account not found or invalid credentials!', 'error')
    
    return render_template('login.html', form=form)


@app.route('/logout')
def logout():
    """Logout from account"""
    session.pop('account_number', None)
    return redirect(url_for('index'))


@app.route('/deposit', methods=['GET', 'POST'])
def deposit():
    """Deposit funds"""
    if 'account_number' not in session:
        return redirect(url_for('login'))
    
    account = banking_system.get_account(session['account_number'])
    if not account or account.is_frozen:
        if account and account.is_frozen:
            flash('Account is frozen. Please contact customer service.', 'error')
        return redirect(url_for('login'))
    
    # Check if email is verified and KYC is approved
    if not account.is_email_verified:
        flash('Please verify your email before making transactions.', 'error')
        return redirect(url_for('dashboard'))
    
    if account.kyc_status != "approved":
        flash('Please complete KYC verification before making transactions.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        amount = request.form.get('amount', 0, type=float)
        
        if amount <= 0:
            flash('Deposit amount must be positive!', 'error')
            return render_template('deposit.html')
        
        if account.deposit(amount):
            banking_system.save_data()
            flash(f'Deposit of ${amount:.2f} successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Deposit failed!', 'error')
    
    return render_template('deposit.html')


@app.route('/withdraw', methods=['GET', 'POST'])
def withdraw():
    """Withdraw funds"""
    if 'account_number' not in session:
        return redirect(url_for('login'))
    
    account = banking_system.get_account(session['account_number'])
    if not account or account.is_frozen:
        if account and account.is_frozen:
            flash('Account is frozen. Please contact customer service.', 'error')
        return redirect(url_for('login'))
    
    # Check if email is verified and KYC is approved
    if not account.is_email_verified:
        flash('Please verify your email before making transactions.', 'error')
        return redirect(url_for('dashboard'))
    
    if account.kyc_status != "approved":
        flash('Please complete KYC verification before making transactions.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        amount = request.form.get('amount', 0, type=float)
        
        if amount <= 0:
            flash('Withdrawal amount must be positive!', 'error')
            return render_template('withdraw.html')
        
        if account.withdraw(amount):
            banking_system.save_data()
            flash(f'Withdrawal of ${amount:.2f} successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Withdrawal failed! Check your balance.', 'error')
    
    return render_template('withdraw.html')


@app.route('/transfer', methods=['GET', 'POST'])
def transfer():
    """Transfer to another bank"""
    if 'account_number' not in session:
        return redirect(url_for('login'))
    
    account = banking_system.get_account(session['account_number'])
    if not account or account.is_frozen:
        if account and account.is_frozen:
            flash('Account is frozen. Please contact customer service.', 'error')
        return redirect(url_for('login'))
    
    # Check if email is verified and KYC is approved
    if not account.is_email_verified:
        flash('Please verify your email before making transactions.', 'error')
        return redirect(url_for('dashboard'))
    
    if account.kyc_status != "approved":
        flash('Please complete KYC verification before making transactions.', 'error')
        return redirect(url_for('dashboard'))
    
    form = TransferForm()
    form.to_bank.choices = [(bank, bank) for bank in banking_system.list_supported_banks()]
    
    if form.validate_on_submit():
        to_bank = form.to_bank.data
        to_account_number = form.to_account_number.data
        amount = form.amount.data
        description = form.description.data
        
        success = banking_system.transfer_to_other_bank(
            session['account_number'], 
            to_bank, 
            to_account_number, 
            amount,
            description
        )
        
        if success:
            flash(f'Transfer of ${amount:.2f} to {to_bank} account {to_account_number} successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Transfer failed! Check your balance and destination bank.', 'error')
    
    return render_template('transfer.html', form=form)


@app.route('/transactions')
def transactions():
    """View transaction history"""
    if 'account_number' not in session:
        return redirect(url_for('login'))
    
    account = banking_system.get_account(session['account_number'])
    if not account:
        return redirect(url_for('login'))
    
    if account.is_frozen:
        flash('Account is frozen. Please contact customer service.', 'error')
        return redirect(url_for('login'))
    
    return render_template('transactions.html', account=account)


if __name__ == '__main__':
    app.run(debug=True)