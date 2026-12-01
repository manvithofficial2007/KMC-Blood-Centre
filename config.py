import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-secret")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "development-jwt-secret")
    JWT_TOKEN_LOCATION = ["cookies"]
    JWT_COOKIE_CSRF_PROTECT = False
    JWT_COOKIE_SECURE = os.getenv("JWT_COOKIE_SECURE", "false").lower() == "true"
    JWT_COOKIE_SAMESITE = "Lax"
    JWT_ACCESS_COOKIE_PATH = "/"
    JWT_ACCESS_TOKEN_EXPIRES = 3600

    MYSQL = {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "blood_bank_portal"),
        "autocommit": False,
    }
    mysql_ssl_ca = os.getenv("MYSQL_SSL_CA", "").strip()
    if mysql_ssl_ca:
        MYSQL.update(
            {
                "ssl_ca": mysql_ssl_ca,
                "ssl_verify_cert": os.getenv(
                    "MYSQL_SSL_VERIFY_CERT", "true"
                ).lower() == "true",
                "ssl_verify_identity": os.getenv(
                    "MYSQL_SSL_VERIFY_IDENTITY", "true"
                ).lower() == "true",
            }
        )

    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "bloodbank")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "change-this-password")
    ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH", "")
    LIFELINK_API_SECRET = os.getenv("LIFELINK_API_SECRET", "")
    CORS_ALLOWED_ORIGINS = [
        origin.strip()
        for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
        if origin.strip()
    ]

    # Blood bank identity — set these in .env to give the portal its own ID
    BLOOD_BANK_ID = os.getenv("BLOOD_BANK_ID") or "kmc-hospital-mangalore-001"
    BLOOD_BANK_NAME = os.getenv("BLOOD_BANK_NAME") or "KMC Blood Bank"
    HOSPITAL_NAME = os.getenv("HOSPITAL_NAME") or "KMC Hospital Mangalore"
    BLOOD_BANK_ADDRESS = (
        os.getenv("BLOOD_BANK_ADDRESS") or "Light House Hill, Hampankatta"
    )
    BLOOD_BANK_CITY = os.getenv("BLOOD_BANK_CITY") or "Mangalore"
    BLOOD_BANK_STATE = os.getenv("BLOOD_BANK_STATE") or "Karnataka"
    BLOOD_BANK_PHONE = os.getenv("BLOOD_BANK_PHONE") or "+91 8972424897"
    BLOOD_BANK_EMAIL = os.getenv("BLOOD_BANK_EMAIL") or "bloodbank@kmchospital.ac.in"
    BLOOD_BANK_LATITUDE = os.getenv("BLOOD_BANK_LATITUDE") or "12.8800"
    BLOOD_BANK_LONGITUDE = os.getenv("BLOOD_BANK_LONGITUDE") or "74.8640"

