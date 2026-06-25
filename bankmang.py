import mysql.connector
from prettytable import PrettyTable
import re

def connect_to_database():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="SUShanth#1978",
        database="bankmanagement"
    )

def create_account(conn):
    cursor = conn.cursor()

    # Loop until valid account holder's name is entered
    while True:
        name = input("Enter account holder's name (must be between 3 to 100 characters and contain only letters): ")
        
        if len(name) < 3 or len(name) > 100 or not re.match("^[A-Za-z ]+$", name):
            print("Error: Name must be at least 3 characters long, no longer than 100 characters, and contain only letters.")
            continue
        
        break  # Name is valid, exit loop

    # Loop until valid balance is entered
    while True:
        try:
            balance = float(input("Enter balance (minimum ₹500): "))
            if balance < 500:
                print("Error: Debit balance must be at least ₹500.")
                continue
        except ValueError:
            print("Error: Please enter a valid numeric balance.")
            continue
        
        break  # Balance is valid, exit loop

    # Insert new account with auto-increment ID
    cursor.execute("INSERT INTO accounts (name, balance) VALUES (%s, %s)", (name, balance))
    conn.commit()
    print("Account created successfully!")



def read_accounts(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts")
    accounts = cursor.fetchall()

    table = PrettyTable()
    table.field_names = ["ID", "Name", "Balance (₹)"]
    
    for account in accounts:
        table.add_row([account[0], account[1], f"₹{account[2]:.2f}"])
    
    print("\nCurrent Accounts:")
    print(table)

def read_deleted_accounts(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM deleted_accounts")
    deleted_accounts = cursor.fetchall()

    table = PrettyTable()
    table.field_names = ["ID", "Name", "Balance (₹)", "Deleted At"]
    
    for account in deleted_accounts:
        table.add_row([account[0], account[1], f"₹{account[2]:.2f}", account[3]])
    
    print("\nDeleted Accounts:")
    print(table)

def update_account(conn):
    account_id = int(input("Enter the ID of the account to update: "))
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE id = %s", (account_id,))
    if not cursor.fetchone():
        print("Error: No account found with the given ID.")
        return

    new_name = input("Enter new name (leave blank to keep current): ")
    if new_name:
        # Validate new name length and check if it only contains letters
        if len(new_name) < 3 or len(new_name) > 100 or not re.match("^[A-Za-z ]+$", new_name):
            print("Error: Name must be at least 3 characters long, no longer than 100 characters, and contain only letters.")
            return

        # Check if new name already exists
        cursor.execute("SELECT * FROM accounts WHERE name = %s", (new_name,))
        if cursor.fetchone():
            print("Error: Account with this name already exists. Please choose a different name.")
            return

    new_balance = input("Enter new balance (leave blank to keep current): ")
    
    update_query = "UPDATE accounts SET "
    updates = []
    
    if new_name:
        updates.append(f"name = '{new_name}'")
    if new_balance:
        try:
            new_balance = float(new_balance)
            if new_balance < 500:
                print("Error: Debit balance must be at least ₹500.")
                return
            updates.append(f"balance = {new_balance:.2f}")
        except ValueError:
            print("Error: Please enter a valid numeric balance.")
            return
    
    if updates:
        update_query += ", ".join(updates) + f" WHERE id = {account_id}"
        cursor.execute(update_query)
        conn.commit()
        print("Account updated successfully!")
    else:
        print("No changes made.")

def delete_account(conn):
    account_id = int(input("Enter the ID of the account to delete: "))
    
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE id = %s", (account_id,))
    account = cursor.fetchone()
    
    if account:
        cursor.execute("INSERT INTO deleted_accounts (id, name, balance, deleted_at) VALUES (%s, %s, %s, NOW())", 
                       (account[0], account[1], account[2]))
        cursor.execute("DELETE FROM accounts WHERE id = %s", (account_id,))
        conn.commit()
        print("Account deleted successfully!")
    else:
        print("Error: Account not found.")

def main():
    conn = connect_to_database()
    if not conn.is_connected():
        print("Error: Could not establish a connection to the database.")
        return

    while True:
        try:
            print("---------BANK MANAGEMENT-----------")
            print("\nMenu:")
            print("1. Create Account")
            print("2. Read Current Accounts")
            print("3. Update Account")
            print("4. Delete Account")
            print("5. Read Deleted Accounts")
            print("6. Exit")
            
            choice = input("Select an option: ")
            
            if choice == '1':
                create_account(conn)
            elif choice == '2':
                read_accounts(conn)
            elif choice == '3':
                update_account(conn)
            elif choice == '4':
                delete_account(conn)
            elif choice == '5':
                read_deleted_accounts(conn)
            elif choice == '6':
                print("Exiting...")
                break
            else:
                print("Invalid option, please try again.")
        except Exception as e:
            print(f"An error occurred: {e}")
            print("Returning to the main menu...")
    
    conn.close()

if __name__ == "__main__":
    main()
