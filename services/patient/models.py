from extensions import db

class Patient(db.Model):
    __tablename__ = "patients"

    patient_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable = False)
    email = db.Column(db.String(100), nullable = False, unique = True)
    phone = db.Column(db.String(20), nullable = False)
    password_hash = db.Column(db.String(255), nullable = False)
    insurance_plan_code = db.Column(db.String(20), nullable = False)
    completed_visits = db.Column(db.Integer, nullable = False, default = 0, server_default="0")
    created_at = db.Column(db.TIMESTAMP, server_default = db.func.current_timestamp())

    def to_dict(self):
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "insurance_plan_code": self.insurance_plan_code,
            "completed_visits": self.completed_visits,
        }