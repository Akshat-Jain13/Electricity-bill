"""Command-line electricity customer and bill manager."""

import os
from decimal import Decimal, InvalidOperation

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def connect():
    required = ("DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError("Set these database variables in .env: " + ", ".join(missing))
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
    )


def read_int(prompt, minimum=None):
    while True:
        try:
            value = int(input(prompt))
            if minimum is not None and value < minimum:
                raise ValueError
            return value
        except ValueError:
            print("Enter a valid whole number.")


def read_decimal(prompt, minimum=None):
    while True:
        try:
            value = Decimal(input(prompt))
            if not value.is_finite() or (minimum is not None and value < minimum):
                raise InvalidOperation
            return value
        except (InvalidOperation, ValueError):
            print("Enter a valid number.")


def add_record():
    values = (
        read_int("IVRS number: ", 1),
        input("Customer name: ").strip(),
        read_int("Pincode: ", 1),
        read_decimal("Latest reading: ", Decimal("0")),
        read_decimal("Bill amount: ", Decimal("0")),
        input("Status (PAID/UNPAID): ").strip().upper(),
    )
    if not values[1] or values[5] not in ("PAID", "UNPAID"):
        print("Name is required and status must be PAID or UNPAID.")
        return
    with connect() as db:
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO EB (IVRS, CNAME, PINCODE, LATESTREADING, AMOUNT, STATUS) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            values,
        )
        db.commit()
    print("Record added.")


def list_records():
    with connect() as db:
        cursor = db.cursor()
        cursor.execute("SELECT IVRS, CNAME, PINCODE, LATESTREADING, AMOUNT, STATUS FROM EB ORDER BY IVRS")
        rows = cursor.fetchall()
    if not rows:
        print("No records found.")
        return
    for row in rows:
        print(" | ".join(str(value) for value in row))


def update_status():
    ivrs = read_int("IVRS number: ", 1)
    status = input("New status (PAID/UNPAID): ").strip().upper()
    if status not in ("PAID", "UNPAID"):
        print("Status must be PAID or UNPAID.")
        return
    with connect() as db:
        cursor = db.cursor()
        cursor.execute("UPDATE EB SET STATUS = %s WHERE IVRS = %s", (status, ivrs))
        db.commit()
        changed = cursor.rowcount
    print("Record updated." if changed else "IVRS number not found.")


def delete_record():
    ivrs = read_int("IVRS number to delete: ", 1)
    with connect() as db:
        cursor = db.cursor()
        cursor.execute("DELETE FROM EB WHERE IVRS = %s", (ivrs,))
        db.commit()
        changed = cursor.rowcount
    print("Record deleted." if changed else "IVRS number not found.")


def generate_bill():
    ivrs = read_int("IVRS number: ", 1)
    with connect() as db:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT IVRS, CNAME, PINCODE, LATESTREADING, AMOUNT, STATUS FROM EB WHERE IVRS = %s",
            (ivrs,),
        )
        record = cursor.fetchone()
    if record is None:
        print("IVRS number not found.")
        return
    for key, value in record.items():
        print(f"{key}: {value}")


def menu():
    actions = {
        "1": add_record,
        "2": update_status,
        "3": delete_record,
        "4": list_records,
        "5": generate_bill,
    }
    while True:
        print("\n=== Electricity Bill Manager ===")
        print("1. Add record\n2. Update payment status\n3. Delete record")
        print("4. Display records\n5. Generate bill\n6. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "6":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose an option from 1 to 6.")
            continue
        try:
            action()
        except mysql.connector.Error as exc:
            print(f"Database error: {exc}")
        except RuntimeError as exc:
            print(exc)


if __name__ == "__main__":
    menu()
