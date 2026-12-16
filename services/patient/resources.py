import re
from urllib.parse import quote

import requests
from flask import request
from flask_restful import Resource
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from config import APPOINTMENT_URL, BILLING_URL, SERVICE_NAME, SERVICE_TIMEOUT
from errors import ApiError
from extensions import db
from models import Patient

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+$")
PHONE_RE = re.compile(r"^01\d{9}$")
PLAN_CODE_RE = re.compile(r"^[A-Z0-9_-]{1,20}$")


def get_body():
    """Return the JSON body as a dict, or raise 400."""
    data = request.get_json(force=True, silent=True)
    if not isinstance(data, dict):
        raise ApiError(400, "VALIDATION_ERROR", "Request body must be a JSON object")
    return data


def check_plan_exists(plan_code):
    """Ask the Billing Service whether the plan exists"""
    url = f"{BILLING_URL}/api/billing/plans/{quote(plan_code, safe='')}"
    try:
        reply = requests.get(url, timeout=SERVICE_TIMEOUT)
    except requests.exceptions.RequestException:
        raise ApiError(503, "SERVICE_UNAVAILABLE", "Billing service is unavailable")

    if reply.status_code == 200:
        return
    if reply.status_code == 404:
        raise ApiError(400, "VALIDATION_ERROR", f"Insurance plan '{plan_code}' does not exist")
    raise ApiError(503, "SERVICE_UNAVAILABLE", "Billing service returned an unexpected response")


class Health(Resource):
    def get(self):
        return {"service": SERVICE_NAME, "status": "UP"}, 200


class PatientRegister(Resource):
    def post(self):
        data = get_body()
        problems = []

        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            problems.append("name must not be empty")
        elif len(name.strip()) > 100:
            problems.append("name must be at most 100 characters")

        email = data.get("email")
        if (not isinstance(email, str) or not EMAIL_RE.match(email.strip())
                or len(email.strip()) > 100):
            problems.append("email must be a valid address containing @")

        phone = data.get("phone")
        if not isinstance(phone, str) or not PHONE_RE.match(phone.strip()):
            problems.append("phone must be 11 digits starting with 01")

        password = data.get("password")
        if not isinstance(password, str) or len(password) < 6:
            problems.append("password must be at least 6 characters")

        plan_code = data.get("insurance_plan_code")
        if isinstance(plan_code, str):
            plan_code = plan_code.strip().upper() or None      # "" = no insurance
        if plan_code is not None:
            if not isinstance(plan_code, str) or not PLAN_CODE_RE.match(plan_code):
                problems.append("insurance_plan_code is not valid")

        if problems:
            raise ApiError(400, "VALIDATION_ERROR", "; ".join(problems))

        name, email, phone = name.strip(), email.strip().lower(), phone.strip()

        if Patient.query.filter_by(email=email).first():
            raise ApiError(409, "EMAIL_EXISTS", f"Email {email} is already registered")

        if plan_code is not None:
            check_plan_exists(plan_code)

        patient = Patient(
            name=name,
            email=email,
            phone=phone,
            password_hash=generate_password_hash(password),
            insurance_plan_code=plan_code,
        )
        db.session.add(patient)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ApiError(409, "EMAIL_EXISTS", f"Email {email} is already registered")

        return patient.to_dict(), 201


class PatientLogin(Resource):
    def post(self):
        data = get_body()
        email = data.get("email")
        password = data.get("password")
        if (not isinstance(email, str) or not email.strip()
                or not isinstance(password, str) or not password):
            raise ApiError(400, "VALIDATION_ERROR", "email and password are required")

        patient = Patient.query.filter_by(email=email.strip().lower()).first()
        if patient is None or not check_password_hash(patient.password_hash, password):
            raise ApiError(401, "INVALID_CREDENTIALS", "Wrong email or password")

        return {"patient_id": patient.patient_id, "name": patient.name}, 200


class PatientDetail(Resource):
    def get(self, patient_id):
        patient = db.session.get(Patient, patient_id)
        if patient is None:
            raise ApiError(404, "NOT_FOUND", f"Patient {patient_id} not found")
        return patient.to_dict(), 200


class PatientVisits(Resource):
    """Called by the Appointment Service when a visit is completed."""

    def put(self, patient_id):
        changed = Patient.query.filter_by(patient_id=patient_id).update(
            {Patient.completed_visits: Patient.completed_visits + 1},
            synchronize_session=False,
        )
        if changed == 0:
            db.session.rollback()
            raise ApiError(404, "NOT_FOUND", f"Patient {patient_id} not found")
        db.session.commit()

        patient = db.session.get(Patient, patient_id)
        return patient.to_dict(), 200

def fetch_appointments(patient_id):
    """Return the patient's appointments, or None if they can't be fetched."""
    try:
        reply = requests.get(f"{APPOINTMENT_URL}/api/appointments",
                                params={"patient_id": patient_id},
                                timeout=SERVICE_TIMEOUT)
        if reply.status_code == 200:
            appointments = reply.json()
            if isinstance(appointments, list):
                return appointments
    except (requests.exceptions.RequestException, ValueError):
        pass
    return None


class PatientAppointments(Resource):
    def get(self, patient_id):
        patient = db.session.get(Patient, patient_id)
        if patient is None:
            raise ApiError(404, "NOT_FOUND", f"Patient {patient_id} not found")

        appointments = fetch_appointments(patient_id)
        if appointments is None:
            raise ApiError(503, "SERVICE_UNAVAILABLE", "Appointment service is unavailable")

        return {**patient.to_dict(), "appointments": appointments}, 200