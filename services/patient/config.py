import os

T = 5
CLINIC_NAME= f"MediBook-{T}"

SERVICE_NAME = "patient"
PORT = 5004

BILLING_URL = os.getenv("BILLING_URL", "http://127.0.0.1:5003")
APPOINTMENT_URL = os.getenv("APPOINTMENT_URL", "http://127.0.0.1:5001")
SERVICE_TIMEOUT = 3


class Config:
    
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://clinic_user:medibook5@localhost:3306/clinic_system",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False