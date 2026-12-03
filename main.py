"""
main.py
Main program for the Malaysian Tax Input Program (YA 2026).

Run this file in VS Code:
    python main.py
"""

import pandas as pd
from functions import (
    initialise_csv_files,
    validate_ic,
    register_user,
    authenticate_user,
    calculate_income_tax,
    save_tax_record,
    retrieve_tax_records,
    save_test_cases,
    retrieve_test_cases,
)


def get_non_negative_number(prompt):
    """Get a valid non-negative number from the user."""
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("Please enter a number that is zero or above.")
            else:
                return value
        except ValueError:
            print("Invalid input. Please enter numbers only.")


def registration_menu():
    """Collect details and register a new user."""
    print("\n--- USER REGISTRATION ---")
    user_id = input("Create User ID: ").strip()

    while True:
        ic_number = input("Enter your 12-digit IC number: ").strip()
        ic_last_four = validate_ic(ic_number)

        if ic_last_four is None:
            print("Invalid IC number. It must contain exactly 12 digits.")
        else:
            break

    success, message = register_user(user_id, ic_last_four)
    print(message)
    if success:
        print("Your login password is the last four digits of your IC number.")
        print("For privacy, this program stores only those four digits, not the full IC.")


def login_menu():
    """Log in an existing user."""
    print("\n--- USER LOGIN ---")
    user_id = input("User ID: ").strip()
    password = input("Password (last four IC digits): ").strip()

    if authenticate_user(user_id, password):
        print(f"\nLogin successful. Welcome, {user_id}!")
        user_dashboard(user_id)
    else:
        print("\nLogin failed. Incorrect User ID or password.")


def calculate_tax_menu(user_id):
    """Get income details, calculate tax, and save the record."""
    print("\n--- INCOME TAX CALCULATION (YA 2026) ---")
    annual_income = get_non_negative_number("Enter annual income (RM): ")
    total_tax_relief = get_non_negative_number("Enter total eligible tax relief (RM): ")

    result = calculate_income_tax(annual_income, total_tax_relief)

    print("\n========== TAX CALCULATION RESULT ==========")
    print(f"Annual Income          : RM {annual_income:,.2f}")
    print(f"Total Tax Relief       : RM {total_tax_relief:,.2f}")
    print(f"Chargeable Income      : RM {result['Chargeable Income (RM)']:,.2f}")
    print(f"Tax Before Rebate      : RM {result['Tax Before Rebate (RM)']:,.2f}")
    print(f"Tax Rebate             : RM {result['Tax Rebate (RM)']:,.2f}")
    print(f"Final Tax Payable      : RM {result['Final Tax Payable (RM)']:,.2f}")
    print("============================================")

    # Demonstrate list -> dictionary -> pandas DataFrame.
    collected_information = [
        user_id,
        "",
        2026,
        annual_income,
        total_tax_relief,
        result["Chargeable Income (RM)"],
        result["Tax Before Rebate (RM)"],
        result["Tax Rebate (RM)"],
        result["Final Tax Payable (RM)"],
    ]

    keys = [
        "User ID",
        "Test Case ID",
        "Year of Assessment",
        "Annual Income (RM)",
        "Total Tax Relief (RM)",
        "Chargeable Income (RM)",
        "Tax Before Rebate (RM)",
        "Tax Rebate (RM)",
        "Final Tax Payable (RM)",
    ]

    tax_record = dict(zip(keys, collected_information))
    tax_dataframe = pd.DataFrame([tax_record])

    print("\nData converted from list to dictionary and pandas DataFrame:")
    print(tax_dataframe.to_string(index=False))

    save_tax_record(tax_record)
    print("\nTax record saved successfully in tax_records.csv.")


def view_records_menu(user_id):
    """Display previously saved tax records for the logged-in user."""
    print("\n--- MY SAVED TAX RECORDS ---")
    records_df = retrieve_tax_records(user_id)

    if records_df.empty:
        print("No tax records found.")
    else:
        print(records_df.to_string(index=False))


def user_dashboard(user_id):
    """Display functions available after successful login."""
    while True:
        print("\n========== USER MENU ==========")
        print("1. Calculate income tax")
        print("2. View my saved tax records")
        print("3. Log out")
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            calculate_tax_menu(user_id)
        elif choice == "2":
            view_records_menu(user_id)
        elif choice == "3":
            print("You have logged out.")
            break
        else:
            print("Invalid choice. Please select 1, 2 or 3.")


def test_cases_menu():
    """Run and display the five tax test cases required by the assignment."""
    print("\n--- RUNNING FIVE ASSIGNMENT TEST CASES ---")
    test_df = save_test_cases()
    print(test_df.to_string(index=False))

    print("\n--- RETRIEVING TEST CASES FROM CSV USING PANDAS ---")
    retrieved_df = retrieve_test_cases()
    if retrieved_df.empty:
        print("No test cases found.")
    else:
        print(retrieved_df.to_string(index=False))


def main():
    """Main menu of the program."""
    initialise_csv_files()

    while True:
        print("\n======================================")
        print("   MALAYSIAN TAX INPUT PROGRAM")
        print("             YA 2026")
        print("======================================")
        print("1. Register")
        print("2. Login")
        print("3. Run five assignment test cases")
        print("4. Exit")

        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            registration_menu()
        elif choice == "2":
            login_menu()
        elif choice == "3":
            test_cases_menu()
        elif choice == "4":
            print("Thank you for using the Malaysian Tax Input Program.")
            break
        else:
            print("Invalid choice. Please select 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
