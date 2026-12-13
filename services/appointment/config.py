import os
T = 5

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://clinic_user:medibook5@localhost:3306/clinic_system")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DOCTOR_URL       = "http://127.0.0.1:5002"
    BILLING_URL      = "http://127.0.0.1:5003"
    PATIENT_URL      = "http://127.0.0.1:5004"
    NOTIFICATION_URL = "http://127.0.0.1:5005"
    TIMEOUT = 3