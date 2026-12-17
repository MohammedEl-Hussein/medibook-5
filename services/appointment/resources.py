from datetime import datetime

from flask import request
from flask_restful import Resource
from sqlalchemy import update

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

def reserve_slot(slot_id):
    """Best-effort re-reservation (used only to undo a failed cancel)."""
    try:
        call("Doctor", "PUT", f"{Config.DOCTOR_URL}/api/slots/{slot_id}/reserve")
    except ApiError:
        pass


def cancel_invoice(appointment_id):
    """Best-effort: Billing may have saved the invoice even though we got no
    reply in time, so compensation cancels it too."""
    try:
        call("Billing", "PUT",
             f"{Config.BILLING_URL}/api/billing/invoices/{appointment_id}/cancel")
    except ApiError:
        pass


def move_slot(appointment_id, old_slot_id, new_slot_id):
    """Atomic slot change, only while CONFIRMED and still on the old slot.
    Returns the number of rows changed."""
    result = db.session.execute(
        update(Appointment)
        .where(Appointment.appointment_id == appointment_id,
               Appointment.status == "CONFIRMED",
               Appointment.slot_id == old_slot_id)
        .values(slot_id=new_slot_id))
    db.session.commit()
    return result.rowcount


def set_status(appointment_id, expected, new):
    """Atomic status change: only succeeds if the row still has the expected
    status. Returns the number of rows changed (0 = someone else got there first)."""
    result = db.session.execute(
        update(Appointment)
        .where(Appointment.appointment_id == appointment_id,
               Appointment.status == expected)
        .values(status=new))
    db.session.commit()
    return result.rowcount


def load_confirmed(appointment_id):
    """404 if missing, 409 INVALID_STATUS if not CONFIRMED."""
    appt = db.session.get(Appointment, appointment_id)
    if appt is None:
        raise ApiError(404, "NOT_FOUND", f"Appointment {appointment_id} not found")
    if appt.status != "CONFIRMED":
        raise ApiError(409, "INVALID_STATUS",
                       f"Appointment {appointment_id} is {appt.status}, not CONFIRMED")
    return appt


def notify(appointment_id, kind):
    """Send a notification. A failure never fails the main operation."""
    try:
        status, _ = call("Notification", "POST",
                         f"{Config.NOTIFICATION_URL}/api/notifications/send",
                         json={"appointment_id": appointment_id, "type": kind})
        return "SENT" if status == 201 else "FAILED"
    except ApiError:
        return "FAILED"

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
            cancel_invoice(appointment_id)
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
    # GET /api/appointments?patient_id=3                  (newest first)
    # GET /api/appointments?doctor_id=1&date=2026-12-27   (F1 doctor dashboard)
    def get(self):
        if "doctor_id" in request.args:
            return self.for_doctor()

        raw = request.args.get("patient_id")
        if raw is None or not raw.strip().isdigit() or int(raw) < 1:
            raise ApiError(400, "VALIDATION_ERROR", "patient_id is required and must be a positive integer")
        rows = (Appointment.query.filter_by(patient_id=int(raw))
                .order_by(Appointment.created_at.desc(), Appointment.appointment_id.desc())
                .all())
        return [a.to_dict() for a in rows], 200

    def for_doctor(self):
        raw = request.args.get("doctor_id", "").strip()
        if not raw.isdecimal() or int(raw) < 1:
            raise ApiError(400, "VALIDATION_ERROR", "doctor_id must be a positive integer")
        day = request.args.get("date", "").strip()
        try:
            day = datetime.strptime(day, "%Y-%m-%d").date().isoformat()
        except ValueError:
            raise ApiError(400, "VALIDATION_ERROR", "date is required in YYYY-MM-DD format")

        # Our table has no date column, so ask the Doctor service for each slot
        result, names = [], {}
        for appt in Appointment.query.filter_by(doctor_id=int(raw)).all():
            status, slot = call("Doctor", "GET",
                                f"{Config.DOCTOR_URL}/api/slots/{appt.slot_id}")
            if status == 404:
                continue
            if status != 200:
                raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an unexpected response")
            if slot["slot_date"] != day:
                continue

            pid = appt.patient_id
            if pid not in names:
                status, patient = call("Patient", "GET",
                                       f"{Config.PATIENT_URL}/api/patients/{pid}")
                if status not in (200, 404):
                    raise ApiError(503, "SERVICE_UNAVAILABLE", "Patient service returned an unexpected response")
                names[pid] = patient["name"] if status == 200 else "Unknown patient"

            result.append({**appt.to_dict(), "patient_name": names[pid],
                           "slot_date": slot["slot_date"],
                           "start_time": slot["start_time"]})

        result.sort(key=lambda a: (a["start_time"], a["appointment_id"]))
        return result, 200

class CancelAppointment(Resource):
    # PUT /api/appointments/<id>/cancel   (section 6.2)
    def put(self, appointment_id):
        appt = load_confirmed(appointment_id)                        # step 1
        slot_id = appt.slot_id

        if set_status(appointment_id, "CONFIRMED", "CANCELLED") == 0:   # step 2
            raise ApiError(409, "INVALID_STATUS", "Appointment was changed by another request")

        try:                                                         # step 3: free the slot
            status, _ = call("Doctor", "PUT", f"{Config.DOCTOR_URL}/api/slots/{slot_id}/release")
            if status not in (200, 409):          # 409 = slot was already free: fine
                raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an unexpected response")
        except ApiError as e:
            set_status(appointment_id, "CANCELLED", "CONFIRMED")     # undo step 2
            raise ApiError(503, "SERVICE_UNAVAILABLE",
                           f"Cancel failed, nothing was changed: {e.message}")

        try:                                                         # step 4: cancel the invoice
            status, _ = call("Billing", "PUT",
                             f"{Config.BILLING_URL}/api/billing/invoices/{appointment_id}/cancel")
            if status not in (200, 404, 409):     # 409/404 = nothing left to cancel: fine
                raise ApiError(503, "SERVICE_UNAVAILABLE", "Billing service returned an unexpected response")
        except ApiError as e:
            reserve_slot(slot_id)                                    # undo step 3
            set_status(appointment_id, "CANCELLED", "CONFIRMED")     # undo step 2
            raise ApiError(503, "SERVICE_UNAVAILABLE",
                           f"Cancel failed, nothing was changed: {e.message}")

        notification = notify(appointment_id, "CANCELLED")           # step 5
        result = db.session.get(Appointment, appointment_id).to_dict()   # step 6
        result["notification"] = notification
        return result, 200


class CompleteAppointment(Resource):
    # PUT /api/appointments/<id>/complete   (section 6.3)
    def put(self, appointment_id):
        appt = load_confirmed(appointment_id)                        # step 1
        patient_id = appt.patient_id

        if set_status(appointment_id, "CONFIRMED", "COMPLETED") == 0:   # step 2
            raise ApiError(409, "INVALID_STATUS", "Appointment was changed by another request")

        try:                                                         # step 3: +1 completed visit
            status, _ = call("Patient", "PUT",
                             f"{Config.PATIENT_URL}/api/patients/{patient_id}/visits")
            if status != 200:
                raise ApiError(503, "SERVICE_UNAVAILABLE", "Patient service returned an unexpected response")
        except ApiError as e:
            set_status(appointment_id, "COMPLETED", "CONFIRMED")     # undo step 2
            raise ApiError(503, "SERVICE_UNAVAILABLE",
                           f"Complete failed, nothing was changed: {e.message}")

        notification = notify(appointment_id, "COMPLETED")           # step 4
        result = db.session.get(Appointment, appointment_id).to_dict()   # step 5
        result["notification"] = notification
        return result, 200


class RescheduleAppointment(Resource):
    # PUT /api/appointments/<id>/reschedule   {"new_slot_id": 3}   (F2)
    def put(self, appointment_id):
        data = request.get_json(force=True, silent=True)
        if not isinstance(data, dict) or not positive_int(data.get("new_slot_id")):
            raise ApiError(400, "VALIDATION_ERROR", "new_slot_id must be a positive integer")
        new_slot_id = data["new_slot_id"]

        appt = load_confirmed(appointment_id)
        old_slot_id, doctor_id = appt.slot_id, appt.doctor_id

        status, slot = call("Doctor", "GET", f"{Config.DOCTOR_URL}/api/slots/{new_slot_id}")
        if status == 404:
            raise ApiError(404, "NOT_FOUND", f"Slot {new_slot_id} not found")
        if status != 200:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an unexpected response")
        if slot.get("doctor_id") != doctor_id:
            raise ApiError(400, "VALIDATION_ERROR",
                           f"Slot {new_slot_id} belongs to a different doctor")

        # 1. reserve the new slot first
        status, _ = call("Doctor", "PUT", f"{Config.DOCTOR_URL}/api/slots/{new_slot_id}/reserve")
        if status == 409:
            raise ApiError(409, "SLOT_NOT_AVAILABLE", f"Slot {new_slot_id} is already booked")
        if status != 200:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an unexpected response")

        # 2. release the old slot
        try:
            status, _ = call("Doctor", "PUT", f"{Config.DOCTOR_URL}/api/slots/{old_slot_id}/release")
            if status not in (200, 409):
                raise ApiError(503, "SERVICE_UNAVAILABLE", "Doctor service returned an unexpected response")
        except ApiError as e:
            release_slot(new_slot_id)
            raise ApiError(503, "SERVICE_UNAVAILABLE",
                           f"Reschedule failed, nothing was changed: {e.message}")

        # 3. update the appointment
        try:
            changed = move_slot(appointment_id, old_slot_id, new_slot_id)
        except Exception:
            db.session.rollback()
            reserve_slot(old_slot_id)
            release_slot(new_slot_id)
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Database is temporarily unavailable")
        if changed == 0:
            # cancelled/completed/moved by another request in the meantime
            db.session.rollback()
            current = db.session.get(Appointment, appointment_id)
            if current.status != "CANCELLED" and current.slot_id == old_slot_id:
                reserve_slot(old_slot_id)
            release_slot(new_slot_id)
            raise ApiError(409, "INVALID_STATUS", "Appointment was changed by another request")

        # 4. notify (the invoice does not change: same doctor, same fee)
        notification = notify(appointment_id, "RESCHEDULED")
        result = db.session.get(Appointment, appointment_id).to_dict()
        result["slot"] = {"slot_id": new_slot_id, "slot_date": slot["slot_date"],
                          "start_time": slot["start_time"]}
        result["notification"] = notification
        return result, 200