"""
functions.py
Functions for the Malaysian Tax Input Program (YA 2026).
"""

import os
import re
import pandas as pd

USERS_FILE = "users.csv"
TAX_FILE = "tax_records.csv"

USER_COLUMNS = ["User ID", "IC Last 4 Digits"]
TAX_COLUMNS = [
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


def initialise_csv_files():
    """Create the CSV files with headers if they do not exist."""
    if not os.path.exists(USERS_FILE):
        pd.DataFrame(columns=USER_COLUMNS).to_csv(USERS_FILE, index=False)

    if not os.path.exists(TAX_FILE):
        pd.DataFrame(columns=TAX_COLUMNS).to_csv(TAX_FILE, index=False)


def validate_user_id(user_id):
    """Check that a User ID is not empty and contains no comma."""
    return bool(user_id.strip()) and "," not in user_id


def validate_ic(ic_number):
    """Accept a 12-digit IC number and return its last four digits."""
    ic_number = ic_number.strip()
    if re.fullmatch(r"\d{12}", ic_number):
        return ic_number[-4:]
    return None


def register_user(user_id, ic_last_four):
    """Register a new user. Only the last four IC digits are stored."""
    initialise_csv_files()
    users_df = pd.read_csv(USERS_FILE, dtype=str)

    if not validate_user_id(user_id):
        return False, "User ID cannot be empty."

    if not re.fullmatch(r"\d{4}", ic_last_four):
        return False, "The password must contain exactly four digits."

    if not users_df.empty and (users_df["User ID"] == user_id).any():
        return False, "This User ID is already registered."

    new_user = pd.DataFrame([{
        "User ID": user_id,
        "IC Last 4 Digits": ic_last_four
    }])
    users_df = pd.concat([users_df, new_user], ignore_index=True)
    users_df.to_csv(USERS_FILE, index=False)
    return True, "Registration successful."


def authenticate_user(user_id, password):
    """Verify a user's ID and four-digit password."""
    initialise_csv_files()
    users_df = pd.read_csv(USERS_FILE, dtype=str)

    if users_df.empty:
        return False

    matched = users_df[
        (users_df["User ID"] == user_id) &
        (users_df["IC Last 4 Digits"] == password)
    ]
    return not matched.empty


def calculate_income_tax(annual_income, total_tax_relief):
    """
    Calculate Malaysian resident individual income tax for YA 2026.
    Each progressive rate applies only to the income within its tax band.
    """
    chargeable_income = max(0.0, annual_income - total_tax_relief)

    tax_bands = [
        (5000, 0.00),
        (20000, 0.01),
        (35000, 0.03),
        (50000, 0.06),
        (70000, 0.11),
        (100000, 0.19),
        (400000, 0.25),
        (600000, 0.26),
        (2000000, 0.28),
        (float("inf"), 0.30),
    ]

    tax_before_rebate = 0.0
    previous_limit = 0.0

    for upper_limit, rate in tax_bands:
        if chargeable_income > previous_limit:
            taxable_amount = min(chargeable_income, upper_limit) - previous_limit
            tax_before_rebate += taxable_amount * rate
        previous_limit = upper_limit
        if chargeable_income <= upper_limit:
            break

    # RM400 individual rebate is available when chargeable income
    # does not exceed RM35,000. The rebate cannot exceed tax payable.
    if chargeable_income <= 35000:
        tax_rebate = min(400.0, tax_before_rebate)
    else:
        tax_rebate = 0.0

    final_tax_payable = max(0.0, tax_before_rebate - tax_rebate)

    return {
        "Chargeable Income (RM)": round(chargeable_income, 2),
        "Tax Before Rebate (RM)": round(tax_before_rebate, 2),
        "Tax Rebate (RM)": round(tax_rebate, 2),
        "Final Tax Payable (RM)": round(final_tax_payable, 2),
    }


def save_tax_record(record):
    """Append one tax record to tax_records.csv without deleting old records."""
    initialise_csv_files()
    records_df = pd.read_csv(TAX_FILE)
    new_record_df = pd.DataFrame([record], columns=TAX_COLUMNS)
    records_df = pd.concat([records_df, new_record_df], ignore_index=True)
    records_df.to_csv(TAX_FILE, index=False)


def retrieve_tax_records(user_id):
    """Retrieve tax records belonging to one user."""
    initialise_csv_files()
    records_df = pd.read_csv(TAX_FILE)

    if records_df.empty:
        return records_df

    return records_df[records_df["User ID"] == user_id]


def save_test_cases():
    """Calculate and save the five assignment test cases."""
    test_cases = [
        ("T01", 9000, 9000),
        ("T02", 40000, 9000),
        ("T03", 65000, 14000),
        ("T04", 120000, 18000),
        ("T05", 83000, 12000),
    ]

    initialise_csv_files()
    records_df = pd.read_csv(TAX_FILE)

    # Remove old system test rows first, so running this option again
    # will not create duplicate T01-T05 records.
    if not records_df.empty:
        records_df = records_df[records_df["User ID"] != "SYSTEM_TEST"]

    test_records = []
    for test_id, income, relief in test_cases:
        result = calculate_income_tax(income, relief)
        test_records.append({
            "User ID": "SYSTEM_TEST",
            "Test Case ID": test_id,
            "Year of Assessment": 2026,
            "Annual Income (RM)": income,
            "Total Tax Relief (RM)": relief,
            **result,
        })

    test_df = pd.DataFrame(test_records, columns=TAX_COLUMNS)
    records_df = pd.concat([records_df, test_df], ignore_index=True)
    records_df.to_csv(TAX_FILE, index=False)
    return test_df


def retrieve_test_cases():
    """Retrieve the five system test cases from the CSV file."""
    initialise_csv_files()
    records_df = pd.read_csv(TAX_FILE)
    if records_df.empty:
        return records_df
    return records_df[records_df["User ID"] == "SYSTEM_TEST"]
