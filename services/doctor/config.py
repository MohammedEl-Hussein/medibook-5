import os

T = 5
CLINIC_NAME = f"MediBook-{T}"

SERVICE_NAME = "doctor"
PORT = 5002

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://clinic_user:medibook5@localhost:3306/clinic_system",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}   # reconnect if MySQL dropped the connection
    JSON_SORT_KEYS = False