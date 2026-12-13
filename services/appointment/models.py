from sqlalchemy import func
from extensions import db

class Appointment(db.Model):
    __tablename__ = "appointments"
    appointment_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, nullable=False)
    doctor_id  = db.Column(db.Integer, nullable=False)
    slot_id    = db.Column(db.Integer, nullable=False)
    reason     = db.Column(db.String(255))
    status = db.Column(db.Enum("CONFIRMED", "CANCELLED", "COMPLETED"),
                       nullable=False, default="CONFIRMED",
                       server_default="CONFIRMED")
    created_at = db.Column(db.DateTime, server_default=func.now())
    updated_at = db.Column(db.DateTime, server_default=func.now(), onupdate=func.now())

    def to_dict(self):
        return {"appointment_id": self.appointment_id, "patient_id": self.patient_id,
                "doctor_id": self.doctor_id, "slot_id": self.slot_id,
                "reason": self.reason, "status": self.status,
                "created_at": self.created_at.isoformat() if self.created_at else None,
                "updated_at": self.updated_at.isoformat() if self.updated_at else None}