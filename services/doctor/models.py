from extensions import db

class Doctor(db.Model):
    __tablename__ = "doctors"

    doctor_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    specialty = db.Column(db.String(50), nullable=False)
    consultation_fee = db.Column(db.Numeric(10, 2), nullable=False)
    room = db.Column(db.String(20))

    slots = db.relationship("Slot", backref="doctor", lazy=True)

    def to_dict(self):
        return {
            "doctor_id": self.doctor_id,
            "name": self.name,
            "specialty": self.specialty,
            "consultation_fee": float(self.consultation_fee),  # Decimal -> float
            "room": self.room,
        }


class Slot(db.Model):
    __tablename__ = "slots"
    __table_args__ = (
        db.UniqueConstraint("doctor_id", "slot_date", "start_time",
                            name="uq_slot_doctor_date_time"),
    )

    slot_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.doctor_id"), nullable=False)
    slot_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    status = db.Column(
        db.Enum("AVAILABLE", "BOOKED", name="slot_status"),
        nullable=False,
        default="AVAILABLE",
        server_default="AVAILABLE",
    )

    def to_dict(self):
        return {
            "slot_id": self.slot_id,
            "doctor_id": self.doctor_id,
            "slot_date": self.slot_date.isoformat(),             # YYYY-MM-DD
            "start_time": self.start_time.strftime("%H:%M"),     # HH:MM
            "status": self.status,
        }