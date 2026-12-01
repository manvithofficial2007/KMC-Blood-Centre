from config import Config
from database import get_connection


def public_profile():
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT blood_bank_id, blood_bank_name, hospital_name, email, phone, "
            "address, city, state, latitude, longitude "
            "FROM blood_bank_profile ORDER BY id LIMIT 1"
        )
        return cursor.fetchone()
    finally:
        conn.close()


def save_blood_bank_profile(profile):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id FROM blood_bank_profile ORDER BY id LIMIT 1 FOR UPDATE"
        )
        existing = cursor.fetchone()

        lat = profile.get("latitude")
        lon = profile.get("longitude")
        lat = float(lat) if lat not in (None, "") else None
        lon = float(lon) if lon not in (None, "") else None

        values = (
            profile.get("blood_bank_id", ""),
            profile["blood_bank_name"],
            profile.get("hospital_name", ""),
            profile.get("email", ""),
            profile["phone"],
            profile.get("address", ""),
            profile["city"],
            profile.get("state", ""),
            lat,
            lon,
        )
        if existing:
            cursor.execute(
                """
                UPDATE blood_bank_profile
                SET blood_bank_id=%s, blood_bank_name=%s, hospital_name=%s,
                    email=%s, phone=%s, address=%s, city=%s, state=%s,
                    latitude=%s, longitude=%s
                WHERE id=%s
                """,
                values + (existing["id"],),
            )
        else:
            cursor.execute(
                """
                INSERT INTO blood_bank_profile
                    (blood_bank_id, blood_bank_name, hospital_name, email,
                     phone, address, city, state, latitude, longitude)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                values,
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_blood_bank_profile():
    """Seed the blood_bank_profile row from environment variables if none exists."""
    if not Config.BLOOD_BANK_ID:
        return  # No identity configured — skip seeding

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, blood_bank_id FROM blood_bank_profile ORDER BY id LIMIT 1"
        )
        existing = cursor.fetchone()
        lat = float(Config.BLOOD_BANK_LATITUDE) if Config.BLOOD_BANK_LATITUDE else None
        lon = float(Config.BLOOD_BANK_LONGITUDE) if Config.BLOOD_BANK_LONGITUDE else None
        values = (
            Config.BLOOD_BANK_ID,
            Config.BLOOD_BANK_NAME,
            Config.HOSPITAL_NAME,
            Config.BLOOD_BANK_EMAIL,
            Config.BLOOD_BANK_PHONE,
            Config.BLOOD_BANK_ADDRESS,
            Config.BLOOD_BANK_CITY,
            Config.BLOOD_BANK_STATE,
            lat,
            lon,
        )

        if existing:
            if not existing["blood_bank_id"]:
                cursor.execute(
                    """
                    UPDATE blood_bank_profile
                    SET blood_bank_id=%s, blood_bank_name=%s, hospital_name=%s,
                        email=%s, phone=%s, address=%s, city=%s, state=%s,
                        latitude=%s, longitude=%s
                    WHERE id=%s AND blood_bank_id=''
                    """,
                    values + (existing["id"],),
                )
                conn.commit()
            return

        cursor.execute(
            """
            INSERT INTO blood_bank_profile
                (blood_bank_id, blood_bank_name, hospital_name, email,
                 phone, address, city, state, latitude, longitude)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            values,
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
