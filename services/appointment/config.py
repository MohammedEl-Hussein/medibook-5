import os
T = 5

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://clinic_user:medibook5@localhost:3306/clinic_system")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DOCTOR_URL       = "http://localhost:5002"
    BILLING_URL      = "http://localhost:5003"
    PATIENT_URL      = "http://localhost:5004"
    NOTIFICATION_URL = "http://localhost:5005"
    TIMEOUT = 3