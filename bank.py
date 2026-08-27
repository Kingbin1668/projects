
import abc # For Abstract Base Classes
from reportlab.pdfgen import canvas
from datetime import datetime

# 1. Abstraction (via ABC) and Encapsulation
# The Account class defines a common interface for all bank accounts
class Account(abc.ABC):
    def __init__(self, account_number, initial_balance=0, pin=None):
        # Encapsulation: Using private-like attributes with single underscore
        self._account_number = account_number
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative.")
        self._balance = initial_balance
        # Store PIN as a string. If None is passed, no PIN is set.
        self._pin = str(pin) if pin is not None else None
        print(f"Account {self._account_number} created with initial balance: ${self._balance:.2f}{' (PIN set)' if self._pin else ' (No PIN set)'}")

    def get_account_number(self):
        return self._account_number

    def get_balance(self):
        return self._balance

    @abc.abstractmethod
    def _verify_pin(self):
        """Abstract method to prompt for and verify the PIN."""
        pass

    @abc.abstractmethod
    def deposit(self, amount):
        pass # Must be implemented by concrete subclasses

    @abc.abstractmethod
    def withdraw(self, amount):
        pass # Must be implemented by concrete subclasses

    @abc.abstractmethod
    def display_account_info(self):
        pass # Must be implemented by concrete subclasses

    @abc.abstractmethod
    def generate_receipt(self, transaction_type, amount, current_balance, description=""):
        pass # Must be implemented by concrete subclasses

    @abc.abstractmethod
    def set_pin(self, new_pin):
        """Abstract method to set or change the account's PIN."""
        pass


# 2. Inheritance and Encapsulation
class CheckingAccount(Account):
    def __init__(self, account_number, initial_balance=0, overdraft_limit=0, pin=None):
        super().__init__(account_number, initial_balance, pin)
        self._overdraft_limit = abs(overdraft_limit) # Ensure positive limit

    def _verify_pin(self):
        """Helper method to prompt for and verify the PIN for CheckingAccount."""
        if self._pin is None:
            return True # No PIN set, no verification needed
        
        entered_pin = input(f"Enter PIN for Checking Account {self._account_number}: ")
        if entered_pin == self._pin:
            return True
        else:
            print("Incorrect PIN. Transaction cancelled.")
            return False

    def deposit(self, amount):
        if not self._verify_pin(): # Verify PIN before deposit
            return
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")

        confirmation = input(f"Confirm deposit of ${amount:.2f} into Checking Account {self._account_number}? (y/n): ")
        if confirmation.lower() != 'y':
            print("Deposit cancelled.")
            return

        self._balance += amount
        print(f"Account {self._account_number}: Deposited ${amount:.2f}. New balance: ${self._balance:.2f}.")
        self.generate_receipt("Deposit", amount, self._balance, f"Deposit to Checking Account {self._account_number}")

    def withdraw(self, amount):
        if not self._verify_pin(): # Verify PIN before withdrawal
            return
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")

        confirmation = input(f"Confirm withdrawal of ${amount:.2f} from Checking Account {self._account_number}? (y/n): ")
        if confirmation.lower() != 'y':
            print("Withdrawal cancelled.")
            return

        if self._balance - amount < -self._overdraft_limit:
            raise ValueError(f"Insufficient funds. Withdrawal would exceed overdraft limit of ${self._overdraft_limit:.2f}.")
        self._balance -= amount
        print(f"Account {self._account_number}: Withdrew ${amount:.2f}. New balance: ${self._balance:.2f}.")
        self.generate_receipt("Withdrawal", amount, self._balance, f"Withdrawal from Checking Account {self._account_number}")

    # Polymorphism: Overriding the abstract method
    def display_account_info(self):
        print(f"\n--- Checking Account (Number: {self._account_number}) ---")
        print(f"  Balance: ${self._balance:.2f}")
        print(f"  Overdraft Limit: ${self._overdraft_limit:.2f}")
        print(f"  PIN Status: {'Set' if self._pin else 'Not Set'}")
        print("--------------------------------------")

    def generate_receipt(self, transaction_type, amount, current_balance, description=""):
        file_name = f"receipt_CHK_{self._account_number}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        p = canvas.Canvas(file_name)
        p.setFont("Helvetica-Bold", 18)
        p.drawString(50, 750, "BANKING TRANSACTION RECEIPT")
        p.setFont("Helvetica", 12)
        p.drawString(50, 720, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        p.drawString(50, 700, f"Account Type: Checking Account")
        p.drawString(50, 680, f"Account Number: {self._account_number}")
        p.drawString(50, 640, f"Transaction Type: {transaction_type}")
        p.drawString(50, 620, f"Amount: ${amount:.2f}")
        p.drawString(50, 600, f"Current Balance: ${current_balance:.2f}")
        p.drawString(50, 580, f"Description: {description}")
        p.save()
        print(f"Receipt generated: {file_name}")

    def set_pin(self, new_pin):
        """Allows setting or changing the account's PIN for CheckingAccount."""
        if self._pin is not None:
            print(f"To change PIN for Checking Account {self._account_number}, please verify your current PIN.")
            if not self._verify_pin():
                print("PIN change cancelled due to incorrect current PIN.")
                return
        self._pin = str(new_pin)
        print(f"PIN for Checking Account {self._account_number} set/changed successfully.")


class SavingsAccount(Account):
    def __init__(self, account_number, initial_balance=0, interest_rate=0.0, pin=None):
        super().__init__(account_number, initial_balance, pin)
        self._interest_rate = interest_rate

    def _verify_pin(self):
        """Helper method to prompt for and verify the PIN for SavingsAccount."""
        if self._pin is None:
            return True # No PIN set, no verification needed
        
        entered_pin = input(f"Enter PIN for Savings Account {self._account_number}: ")
        if entered_pin == self._pin:
            return True
        else:
            print("Incorrect PIN. Transaction cancelled.")
            return False

    def deposit(self, amount):
        if not self._verify_pin(): # Verify PIN before deposit
            return
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")

        confirmation = input(f"Confirm deposit of ${amount:.2f} into Savings Account {self._account_number}? (y/n): ")
        if confirmation.lower() != 'y':
            print("Deposit cancelled.")
            return

        self._balance += amount
        print(f"Account {self._account_number}: Deposited ${amount:.2f}. New balance: ${self._balance:.2f}.")
        self.generate_receipt("Deposit", amount, self._balance, f"Deposit to Savings Account {self._account_number}")

    def withdraw(self, amount):
        if not self._verify_pin(): # Verify PIN before withdrawal
            return
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")

        confirmation = input(f"Confirm withdrawal of ${amount:.2f} from Savings Account {self._account_number}? (y/n): ")
        if confirmation.lower() != 'y':
            print("Withdrawal cancelled.")
            return

        if self._balance < amount:
            raise ValueError("Insufficient funds for this withdrawal.")
        self._balance -= amount
        print(f"Account {self._account_number}: Withdrew ${amount:.2f}. New balance: ${self._balance:.2f}.")
        self.generate_receipt("Withdrawal", amount, self._balance, f"Withdrawal from Savings Account {self._account_number}")

    def apply_interest(self):
        if not self._verify_pin(): # Verify PIN before applying interest
            return
        interest_amount = self._balance * self._interest_rate
        self._balance += interest_amount
        print(f"Account {self._account_number}: Applied interest of ${interest_amount:.2f}. New balance: ${self._balance:.2f}.")
        self.generate_receipt("Interest Applied", interest_amount, self._balance, f"Interest applied to Savings Account {self._account_number}")

    # Polymorphism: Overriding the abstract method
    def display_account_info(self):
        print(f"\n--- Savings Account (Number: {self._account_number}) ---")
        print(f"  Balance: ${self._balance:.2f}")
        print(f"  Interest Rate: {self._interest_rate * 100:.2f}%")
        print(f"  PIN Status: {'Set' if self._pin else 'Not Set'}")
        print("-------------------------------------")

    def generate_receipt(self, transaction_type, amount, current_balance, description=""):
        file_name = f"receipt_SAV_{self._account_number}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        p = canvas.Canvas(file_name)
        p.setFont("Helvetica-Bold", 18)
        p.drawString(50, 750, "BANKING TRANSACTION RECEIPT")
        p.setFont("Helvetica", 12)
        p.drawString(50, 720, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        p.drawString(50, 700, f"Account Type: Savings Account")
        p.drawString(50, 680, f"Account Number: {self._account_number}")
        p.drawString(50, 640, f"Transaction Type: {transaction_type}")
        p.drawString(50, 620, f"Amount: ${amount:.2f}")
        p.drawString(50, 600, f"Current Balance: ${current_balance:.2f}")
        p.drawString(50, 580, f"Description: {description}")
        p.save()
        print(f"Receipt generated: {file_name}")

    def set_pin(self, new_pin):
        """Allows setting or changing the account's PIN for SavingsAccount."""
        if self._pin is not None:
            print(f"To change PIN for Savings Account {self._account_number}, please verify your current PIN.")
            if not self._verify_pin():
                print("PIN change cancelled due to incorrect current PIN.")
                return
        self._pin = str(new_pin)
        print(f"PIN for Savings Account {self._account_number} set/changed successfully.")


# Interactive section for creating and managing a custom account
print("\n--- Create Your Custom Bank Account ---")

new_account = None
while new_account is None:
    account_type_choice = input("Enter account type (checking/savings): ").lower()
    account_number = input("Enter desired account number: ")
    try:
        initial_balance = float(input("Enter initial balance: "))
        pin_choice = input("Enter a 4-digit PIN (or leave blank for no PIN): ")
        if pin_choice and not (pin_choice.isdigit() and len(pin_choice) == 4):
            print("Invalid PIN. Please enter a 4-digit number or leave blank.")
            continue

        if account_type_choice == 'checking':
            overdraft_limit = float(input("Enter overdraft limit for checking account: "))
            new_account = CheckingAccount(account_number, initial_balance, overdraft_limit, pin=pin_choice if pin_choice else None)
        elif account_type_choice == 'savings':
            interest_rate = float(input("Enter interest rate for savings account (e.g., 0.01 for 1%): "))
            new_account = SavingsAccount(account_number, initial_balance, interest_rate, pin=pin_choice if pin_choice else None)
        else:
            print("Invalid account type. Please choose 'checking' or 'savings'.")

    except ValueError as e:
        print(f"Invalid input: {e}. Please try again.")

if new_account:
    print(f"\nCustom account {new_account.get_account_number()} created successfully!")
    while True:
        print("\n--- Account Operations ---")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. Display Info")
        print("4. Change PIN")
        if isinstance(new_account, SavingsAccount):
            print("5. Apply Interest")
        print("0. Exit")
        
        choice = input("Enter your choice: ")

        try:
            if choice == '1':
                amount = float(input("Enter deposit amount: "))
                new_account.deposit(amount)
            elif choice == '2':
                amount = float(input("Enter withdrawal amount: "))
                new_account.withdraw(amount)
            elif choice == '3':
                new_account.display_account_info()
            elif choice == '4':
                new_pin = input("Enter new 4-digit PIN: ")
                if new_pin.isdigit() and len(new_pin) == 4:
                    new_account.set_pin(new_pin)
                else:
                    print("Invalid PIN. Must be a 4-digit number.")
            elif choice == '5' and isinstance(new_account, SavingsAccount):
                new_account.apply_interest()
            elif choice == '0':
                print("Exiting account operations.")
                break
            else:
                print("Invalid choice. Please try again.")
        except ValueError as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")