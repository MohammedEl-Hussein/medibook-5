from flask import current_app, request
from flask_restful import Resource
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from clients import get_appointment, get_doctor, get_invoice, get_patient, get_slot
from config import SERVICE_NAME
from errors import ApiError
from extensions import db
from messages import build_messages
from models import NOTIFICATION_TYPES, NotificationLog

def is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0

class HealthResource(Resource):
    def get(self):
        # ping the database so a broken DB connection is visible in the logs but still return 200 status code
        try:
            db.session.execute(text("SELECT 1"))
        except Exception as e:  # never crash the health check
            current_app.logger.warning("Database not reachable: %s", e)
        return {"service": SERVICE_NAME, "status": "UP"}, 200

class SendNotificationResource(Resource):
    # POST /api/notifications/send   {"appointment_id": 15, "type": "CONFIRMED"}
    def post(self):
        # ---- validate the body ------------------------------------------
        data = request.get_json(force=True, silent=True)
        if not isinstance(data, dict):
            raise ApiError(400, "VALIDATION_ERROR", "Request body must be a JSON object")

        appointment_id = data.get("appointment_id")
        notification_type = data.get("type")
        problems = []
        if not is_positive_int(appointment_id):
            problems.append("appointment_id must be a positive integer")
        if notification_type not in NOTIFICATION_TYPES:
            problems.append(f"type must be one of {', '.join(NOTIFICATION_TYPES)}")
        if problems:
            raise ApiError(400, "VALIDATION_ERROR", "; ".join(problems))

        # ---- steps 1 to 4: collect the data from the other services -----
        appointment = get_appointment(appointment_id)                  # 1. Appointment
        try:
            patient_id = appointment["patient_id"]
            patient = get_patient(patient_id)                          # 2. Patient
            doctor = get_doctor(appointment["doctor_id"])              # 3a. Doctor
            slot = get_slot(appointment["slot_id"])                    # 3b. Slot
            total = None
            if notification_type == "CONFIRMED":
                total = get_invoice(appointment_id)["total"]           # 4. Billing
            subject, body, sms = build_messages(notification_type, appointment_id,
                                                patient, doctor, slot, total)
        except (KeyError, TypeError, ValueError, AttributeError):
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Another service sent unexpected data")

        # ---- step 5: "send" (print) and log 2 rows ----------------------
        email_text = f"Subject: {subject}\nBody: {body}"
        print(f"EMAIL TO: {patient['email']}\n{email_text}", flush=True)
        print(f"SMS TO: {patient['phone']} | {sms}", flush=True)

        rows = [
            NotificationLog(appointment_id=appointment_id, patient_id=patient_id,
                            channel="EMAIL", type=notification_type, message=email_text),
            NotificationLog(appointment_id=appointment_id, patient_id=patient_id,
                            channel="SMS", type=notification_type, message=sms),
        ]
        try:
            db.session.add_all(rows)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Database is temporarily unavailable")

        return {"logged": len(rows)}, 201


class NotificationListResource(Resource):
    # GET /api/notifications?patient_id=3   (newest first)
    def get(self):
        raw = request.args.get("patient_id", "").strip()
        if not raw.isdigit() or int(raw) < 1:
            raise ApiError(400, "VALIDATION_ERROR",
                           "patient_id is required and must be a positive integer")

        rows = (NotificationLog.query
                .filter_by(patient_id=int(raw))
                .order_by(NotificationLog.sent_at.desc(), NotificationLog.notification_id.desc())
                .all())
        return [row.to_dict() for row in rows], 200