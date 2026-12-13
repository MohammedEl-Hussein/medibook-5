from flask import request
from flask_restful import Resource

from clients import call, error_message
from config import Config
from errors import ApiError
from extensions import db
from models import Appointment


def positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def release_slot(slot_id):
    """Best-effort undo of a reservation (used when a later step fails)."""
    try:
        call("Doctor", "PUT", f"{Config.DOCTOR_URL}/api/slots/{slot_id}/release")
    except ApiError:
        pass


class BookAppointment(Resource):
    # POST /api/appointments/book   (section 6.1)
    def post(self):
        # ---- step 1: validate -------------------------------------------
        data = request.get_json(force=True, silent=True)
        if not isinstance(data, dict):
            raise ApiError(400, "VALIDATION_ERROR", "Request body must be a JSON object")
        problems = [f"{f} must be a positive integer"
                    for f in ("patient_id", "doctor_id", "slot_id")
                    if not positive_int(data.get(f))]
        reason = data.get("reason")
        if not isinstance(reason, str):
            problems.append("reason is required")
        elif len(reason) > 255:
            problems.append("reason must be at most 255 characters")
        if problems:
            raise ApiError(400, "VALIDATION_ERROR", "; ".join(problems))
        patient_id, doctor_id, slot_id = data["patient_id"], data["doctor_id"], data["slot_id"]

        # ---- step 2: patient exists? ------------------------------------
        status, _ = call("Patient", "GET", f"{Config.PATIENT_URL}/api/patients/{patient_id}")
        if status == 404:
            raise ApiError(404, "NOT_FOUND", f"Patient {patient_id} not found")
        if status != 200:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Patient service returned an unexpected response")

        # ---- step 3: slot exists and belongs to this doctor? ------------
        status, slot = call("Doctor", "GET", f"{Config.DOCTOR_URL}/api/slots/{slot_id}")
        if status == 404:
            raise ApiError(404, "NOT_FOUND", f"Slot {slot_id} not found")
        if status != 200:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an unexpected response")
        if slot.get("doctor_id") != doctor_id:
            raise ApiError(400, "VALIDATION_ERROR",
                           f"Slot {slot_id} does not belong to doctor {doctor_id}")

        # doctor name + room for the response (done BEFORE reserving, so a
        # failure here needs no undo)
        status, doctor = call("Doctor", "GET", f"{Config.DOCTOR_URL}/api/doctors/{doctor_id}")
        if status == 404:
            raise ApiError(404, "NOT_FOUND", f"Doctor {doctor_id} not found")
        if status != 200:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an unexpected response")

        # ---- step 4: reserve the slot -----------------------------------
        status, body = call("Doctor", "PUT", f"{Config.DOCTOR_URL}/api/slots/{slot_id}/reserve")
        if status == 409:
            raise ApiError(409, "SLOT_NOT_AVAILABLE", f"Slot {slot_id} is already booked")
        if status == 404:
            raise ApiError(404, "NOT_FOUND", f"Slot {slot_id} not found")
        if status != 200:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an unexpected response")

        # ---- step 5: save the appointment (commit BEFORE notifying) -----
        appt = Appointment(patient_id=patient_id, doctor_id=doctor_id,
                           slot_id=slot_id, reason=reason, status="CONFIRMED")
        try:
            db.session.add(appt)
            db.session.commit()
        except Exception:
            db.session.rollback()
            release_slot(slot_id)          # never leave a slot BOOKED with no appointment
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Database is temporarily unavailable")
        appointment_id = appt.appointment_id

        # ---- step 6: invoice (on failure: compensate and return 503) ----
        try:
            status, invoice = call("Billing", "POST", f"{Config.BILLING_URL}/api/billing/invoices",
                                   json={"appointment_id": appointment_id,
                                         "patient_id": patient_id,
                                         "doctor_id": doctor_id})
            if status != 201:
                raise ApiError(503, "SERVICE_UNAVAILABLE",
                               error_message(invoice, "Billing could not create the invoice"))
        except ApiError as e:
            release_slot(slot_id)
            try:
                appt.status = "CANCELLED"
                db.session.commit()
            except Exception:
                db.session.rollback()
            raise ApiError(503, "SERVICE_UNAVAILABLE",
                           f"Booking cancelled: {e.message}")

        # ---- step 7: notification (failure does NOT fail the booking) ---
        notification = "FAILED"
        try:
            status, _ = call("Notification", "POST",
                             f"{Config.NOTIFICATION_URL}/api/notifications/send",
                             json={"appointment_id": appointment_id, "type": "CONFIRMED"})
            if status == 201:
                notification = "SENT"
        except ApiError:
            pass

        # ---- step 8: response -------------------------------------------
        return {
            "appointment_id": appointment_id,
            "status": "CONFIRMED",
            "doctor": {"doctor_id": doctor["doctor_id"], "name": doctor["name"],
                       "room": doctor["room"]},
            "slot": {"slot_id": slot["slot_id"], "slot_date": slot["slot_date"],
                     "start_time": slot["start_time"]},
            "invoice": {"total": invoice.get("total"),
                        "insurance_covered": invoice.get("insurance_covered"),
                        "booking_fee": invoice.get("booking_fee")},
            "notification": notification,
        }, 201


class AppointmentDetail(Resource):
    # GET /api/appointments/<id>   (Notification calls this)
    def get(self, appointment_id):
        appt = db.session.get(Appointment, appointment_id)
        if appt is None:
            raise ApiError(404, "NOT_FOUND", f"Appointment {appointment_id} not found")
        return appt.to_dict(), 200


class AppointmentList(Resource):
    # GET /api/appointments?patient_id=3   (newest first)
    def get(self):
        raw = request.args.get("patient_id")
        if raw is None or not raw.strip().isdigit() or int(raw) < 1:
            raise ApiError(400, "VALIDATION_ERROR", "patient_id is required and must be a positive integer")
        rows = (Appointment.query.filter_by(patient_id=int(raw))
                .order_by(Appointment.created_at.desc(), Appointment.appointment_id.desc())
                .all())
        return [a.to_dict() for a in rows], 200