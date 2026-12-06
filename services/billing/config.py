import os

TEAM_NUMBER = 5
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"
BOOKING_FEE = 20 + TEAM_NUMBER                
LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)      
LOYALTY_DISCOUNT_PERCENT = 10


DOCTOR_SERVICE_URL = "http://localhost:5002"
PATIENT_SERVICE_URL = "http://localhost:5004"
REQUEST_TIMEOUT = 3


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://clinic_user:medibook5@localhost:3306/clinic_system",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
