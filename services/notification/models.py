from sqlalchemy import func

from extensions import db

CHANNELS = ("EMAIL", "SMS")
NOTIFICATION_TYPES = ("CONFIRMED", "CANCELLED", "COMPLETED", "RESCHEDULED")


class NotificationLog(db.Model):
    __tablename__ = "notification_log"

    notification_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    appointment_id = db.Column(db.Integer, nullable=False)
    patient_id = db.Column(db.Integer, nullable=False)
    channel = db.Column(db.Enum(*CHANNELS, name="notification_channel"), nullable=False)
    type = db.Column(db.String(30), nullable=False)  # CONFIRMED, CANCELLED, COMPLETED, ...
    message = db.Column(db.Text, nullable=False)
    sent_at = db.Column(db.TIMESTAMP, server_default=func.current_timestamp())

    def to_dict(self):
        return {
            "notification_id": self.notification_id,
            "appointment_id": self.appointment_id,
            "patient_id": self.patient_id,
            "channel": self.channel,
            "type": self.type,
            "message": self.message,
            "sent_at": self.sent_at.strftime("%Y-%m-%d %H:%M") if self.sent_at else None,
        }

    def __repr__(self):
        return f"<NotificationLog {self.notification_id} {self.channel} {self.type}>"
