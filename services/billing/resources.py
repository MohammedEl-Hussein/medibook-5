from flask import request
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import InsurancePlan, Invoice
from errors import ApiError, error          # error() is also imported by app.py
from clients import get_doctor, get_patient
from pricing import calculate_price


# ---------------------------------------------------------------- helpers
def get_body():
    """The JSON body as a dict, or 400."""
    data = request.get_json(force=True, silent=True)
    if not isinstance(data, dict):
        raise ApiError(400, "VALIDATION_ERROR", "Request body must be a JSON object")
    return data


def read_ids(data, *fields):
    """Every field must be a positive integer. Reports ALL problems at once."""
    values, problems = [], []
    for f in fields:
        v = data.get(f)
        if isinstance(v, bool) or not isinstance(v, int) or v <= 0:
            problems.append(f"{f} must be a positive integer")
        values.append(v)
    if problems:
        raise ApiError(400, "VALIDATION_ERROR", "; ".join(problems))
    return values


def build_price(patient_id, doctor_id):
    """Section 5.3: ask Doctor (fee) and Patient (plan + visits), read the plan
    from OUR table, then calculate. Returns (price Decimals, plan_code or None)."""
    doctor = get_doctor(doctor_id)
    patient = get_patient(patient_id)

    plan_code = patient.get("insurance_plan_code")
    coverage = cap = None
    if plan_code:                                   # None / "" = no insurance
        plan_code = plan_code.strip().upper()
        plan = db.session.get(InsurancePlan, plan_code)
        if plan is None:
            raise ApiError(404, "NOT_FOUND", f"Insurance plan '{plan_code}' not found")
        coverage, cap = plan.coverage_percent, plan.max_coverage
    else:
        plan_code = None

    try:
        fee = doctor["consultation_fee"]
        visits = int(patient.get("completed_visits") or 0)
    except (KeyError, TypeError, ValueError):
        raise ApiError(503, "SERVICE_UNAVAILABLE", "Another service sent unexpected data")

    return calculate_price(fee, visits, coverage, cap), plan_code


def as_json(price):
    """Decimal -> float so jsonify can send it (money has 2 decimals)."""
    return {k: float(v) for k, v in price.items()}


# ---------------------------------------------------------------- Phase 1
class HealthResource(Resource):
    def get(self):
        return {"service": "billing", "status": "UP"}, 200


class PlanResource(Resource):
    def get(self, plan_code):
        plan = db.session.get(InsurancePlan, plan_code.strip().upper())
        if plan is None:
            return error("NOT_FOUND", f"Insurance plan '{plan_code}' not found", 404)
        return plan.to_dict(), 200


# ---------------------------------------------------------------- Phase 2
class QuoteResource(Resource):
    """POST /api/billing/quote  {patient_id, doctor_id}  -> price, saves NOTHING."""
    def post(self):
        patient_id, doctor_id = read_ids(get_body(), "patient_id", "doctor_id")
        price, plan_code = build_price(patient_id, doctor_id)
        return {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "consultation_fee": float(price["consultation_fee"]),
            "loyalty_discount": float(price["loyalty_discount"]),
            "insurance_plan": plan_code,
            "insurance_covered": float(price["insurance_covered"]),
            "booking_fee": float(price["booking_fee"]),
            "total": float(price["total"]),
        }, 200


class InvoiceListResource(Resource):
    """POST /api/billing/invoices  {appointment_id, patient_id, doctor_id}
    Same calculation as the quote, but SAVED as an invoice."""
    def post(self):
        appointment_id, patient_id, doctor_id = read_ids(
            get_body(), "appointment_id", "patient_id", "doctor_id")

        # one invoice per appointment (also enforced by UNIQUE in the table)
        if Invoice.query.filter_by(appointment_id=appointment_id).first():
            raise ApiError(409, "INVOICE_EXISTS",
                           f"Appointment {appointment_id} already has an invoice")

        price, _plan = build_price(patient_id, doctor_id)

        invoice = Invoice(appointment_id=appointment_id, patient_id=patient_id, **price)
        db.session.add(invoice)
        try:
            db.session.commit()
        except IntegrityError:
            # two requests for the same appointment at the same moment
            db.session.rollback()
            raise ApiError(409, "INVOICE_EXISTS",
                           f"Appointment {appointment_id} already has an invoice")
        db.session.refresh(invoice)          # loads created_at set by MySQL
        return invoice.to_dict(), 201


class InvoiceResource(Resource):
    """GET /api/billing/invoices/<appointment_id>"""
    def get(self, appointment_id):
        invoice = Invoice.query.filter_by(appointment_id=appointment_id).first()
        if invoice is None:
            return error("NOT_FOUND", f"No invoice for appointment {appointment_id}", 404)
        return invoice.to_dict(), 200


class InvoiceCancelResource(Resource):
    """PUT /api/billing/invoices/<appointment_id>/cancel
    Called by the Appointment service when a patient cancels (section 6.2, step 4)."""
    def put(self, appointment_id):
        invoice = Invoice.query.filter_by(appointment_id=appointment_id).first()
        if invoice is None:
            raise ApiError(404, "NOT_FOUND", f"No invoice for appointment {appointment_id}")


        changed = (Invoice.query
                   .filter_by(invoice_id=invoice.invoice_id, status="ISSUED")
                   .update({"status": "CANCELLED"}))
        db.session.commit()
        if changed == 0:
            raise ApiError(409, "INVALID_STATUS",
                           f"Invoice for appointment {appointment_id} is already {invoice.status}")

        db.session.refresh(invoice)
        return invoice.to_dict(), 200
