import unittest
from unittest.mock import MagicMock, patch

from config import Config
from services.lifelink_service import initialize_blood_bank_profile


class BloodBankProfileInitializationTests(unittest.TestCase):
    @patch("services.lifelink_service.get_connection")
    def test_seeds_profile_with_configured_kmc_identity(self, get_connection):
        connection = MagicMock()
        cursor = MagicMock()
        connection.cursor.return_value = cursor
        cursor.fetchone.return_value = None
        get_connection.return_value = connection

        with patch.multiple(
            Config,
            BLOOD_BANK_ID="kmc-hospital-mangalore-001",
            BLOOD_BANK_NAME="KMC Blood Bank",
            HOSPITAL_NAME="KMC Hospital Mangalore",
            BLOOD_BANK_ADDRESS="Light House Hill, Hampankatta",
            BLOOD_BANK_CITY="Mangalore",
            BLOOD_BANK_STATE="Karnataka",
            BLOOD_BANK_PHONE="+91 8972424897",
            BLOOD_BANK_EMAIL="bloodbank@kmchospital.ac.in",
            BLOOD_BANK_LATITUDE="12.8800",
            BLOOD_BANK_LONGITUDE="74.8640",
        ):
            initialize_blood_bank_profile()

        insert_params = cursor.execute.call_args_list[1].args[1]
        self.assertEqual(insert_params[0], "kmc-hospital-mangalore-001")
        self.assertEqual(insert_params[1], "KMC Blood Bank")
        self.assertEqual(insert_params[2], "KMC Hospital Mangalore")
        self.assertEqual(insert_params[8], 12.88)
        self.assertEqual(insert_params[9], 74.864)
        connection.commit.assert_called_once()

    @patch("services.lifelink_service.get_connection")
    def test_repairs_existing_profile_without_identity(self, get_connection):
        connection = MagicMock()
        cursor = MagicMock()
        connection.cursor.return_value = cursor
        cursor.fetchone.return_value = {"id": 7, "blood_bank_id": ""}
        get_connection.return_value = connection

        with patch.multiple(
            Config,
            BLOOD_BANK_ID="kmc-hospital-mangalore-001",
            BLOOD_BANK_NAME="KMC Blood Bank",
            HOSPITAL_NAME="KMC Hospital Mangalore",
            BLOOD_BANK_ADDRESS="Light House Hill, Hampankatta",
            BLOOD_BANK_CITY="Mangalore",
            BLOOD_BANK_STATE="Karnataka",
            BLOOD_BANK_PHONE="+91 8972424897",
            BLOOD_BANK_EMAIL="bloodbank@kmchospital.ac.in",
            BLOOD_BANK_LATITUDE="12.8800",
            BLOOD_BANK_LONGITUDE="74.8640",
        ):
            initialize_blood_bank_profile()

        update_params = cursor.execute.call_args_list[1].args[1]
        self.assertEqual(update_params[0], "kmc-hospital-mangalore-001")
        self.assertEqual(update_params[1], "KMC Blood Bank")
        self.assertEqual(update_params[2], "KMC Hospital Mangalore")
        self.assertEqual(update_params[8], 12.88)
        self.assertEqual(update_params[9], 74.864)
        self.assertEqual(update_params[10], 7)
        connection.commit.assert_called_once()

    @patch("services.lifelink_service.get_connection")
    def test_preserves_profile_that_already_has_an_identity(self, get_connection):
        connection = MagicMock()
        cursor = MagicMock()
        connection.cursor.return_value = cursor
        cursor.fetchone.return_value = {
            "id": 7,
            "blood_bank_id": "another-bank-id",
        }
        get_connection.return_value = connection

        initialize_blood_bank_profile()

        cursor.execute.assert_called_once()
        connection.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
