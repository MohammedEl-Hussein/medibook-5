import os

from dotenv import load_dotenv

load_dotenv()  # reads services/notification/.env if it exists

# ---------------------------------------------------------------- team parameters
TEAM_NUMBER = 5                                   # T
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"          
BOOKING_FEE = 20 + TEAM_NUMBER                    # 25 EGP (used by Billing, kept here for reference)
LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)         # 5 completed visits

# ---------------------------------------------------------------- this service
SERVICE_NAME = "notification"
SERVICE_PORT = 5005

# ---------------------------------------------------------------- other services (used in Phase 2)
APPOINTMENT_SERVICE_URL = os.getenv("APPOINTMENT_SERVICE_URL", "http://localhost:5001")
DOCTOR_SERVICE_URL = os.getenv("DOCTOR_SERVICE_URL", "http://localhost:5002")
BILLING_SERVICE_URL = os.getenv("BILLING_SERVICE_URL", "http://localhost:5003")
PATIENT_SERVICE_URL = os.getenv("PATIENT_SERVICE_URL", "http://localhost:5004")
REQUEST_TIMEOUT = 3  

# ---------------------------------------------------------------- database
DB_USER = os.getenv("DB_USER", "clinic_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "") # (the DB password) are read from the .env file, which is NOT committed to GitHub.
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "clinic_system")


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}  # reconnect if MySQL dropped the connection
    
