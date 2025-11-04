# Live Banking Application

This repository contains three implementations of a banking application with unique account numbers and inter-bank transfer capabilities:

1. A simple command-line application (`banking_app.py`)
2. An interactive command-line application (`interactive_banking_app.py`)
3. A web-based application using Flask (`web_banking_app.py`)

## Features

All implementations include:
- Unique 10-digit account number generation for each user
- Savings account management (deposit, withdrawal)
- Inter-bank transfer capabilities
- Transaction history tracking
- Support for transfers to major banks (Bank of America, Chase, Wells Fargo, CitiBank)

## Running the Applications

### Command-line Versions

1. Simple version:
   ```bash
   python banking_app.py
   ```

2. Interactive version:
   ```bash
   python interactive_banking_app.py
   ```

### Web Version

1. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the Flask application:
   ```bash
   python web_banking_app.py
   ```

3. Open your web browser and go to `http://127.0.0.1:5000`

## Implementation Details

### Account Generation
Each user receives a unique 10-digit account number upon registration. In a production environment, this would be checked against a database to ensure uniqueness.

### Inter-bank Transfers
The application simulates transfers to other banks. In a real-world scenario, this would connect to external banking networks and APIs.

### Security Notes
This is a demonstration application and lacks production security features such as:
- Database storage
- Password protection
- Encryption
- CSRF protection
- Input validation
- Authentication tokens

## File Structure
```
├── banking_app.py              # Simple command-line version
├── interactive_banking_app.py  # Interactive command-line version
├── web_banking_app.py          # Web-based version with Flask
├── requirements.txt            # Dependencies for web version
├── README.md                   # This file
└── templates/                  # HTML templates for web version
    ├── base.html
    ├── index.html
    ├── register.html
    ├── login.html
    ├── dashboard.html
    ├── deposit.html
    ├── withdraw.html
    ├── transfer.html
    └── transactions.html
```