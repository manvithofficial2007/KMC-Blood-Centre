"""Initialize the MySQL schema, administrator account, and blood bank profile."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from database import initialize_schema
from utils.authentication import initialize_admin
from services.lifelink_service import initialize_blood_bank_profile


def main():
    initialize_schema()
    initialize_admin()
    initialize_blood_bank_profile()
    print("Database, administrator and blood bank profile initialized.")


if __name__ == "__main__":
    main()
