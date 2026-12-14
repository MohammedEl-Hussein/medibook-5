"""clients.py - the ONLY place that calls other services (ground rules 1 and 5).

Every call uses timeout=3. A service that is down, too slow or answering
something unexpected becomes 503 SERVICE_UNAVAILABLE, so we never crash.
"""
import requests

from config import (APPOINTMENT_SERVICE_URL, BILLING_SERVICE_URL, DOCTOR_SERVICE_URL,
                    PATIENT_SERVICE_URL, REQUEST_TIMEOUT)
from errors import ApiError


def fetch(service, url, not_found_message):
    """GET url and return its JSON body.

    200 -> the body, 404 -> 404 NOT_FOUND, anything else -> 503.
    """
    try:
        reply = requests.get(url, timeout=REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        raise ApiError(503, "SERVICE_UNAVAILABLE", f"{service} service is unavailable")

    if reply.status_code == 404:
        raise ApiError(404, "NOT_FOUND", not_found_message)
    if reply.status_code != 200:
        raise ApiError(503, "SERVICE_UNAVAILABLE",
                       f"{service} service returned an unexpected response")
    try:
        return reply.json()
    except ValueError:
        raise ApiError(503, "SERVICE_UNAVAILABLE", f"{service} service did not answer with JSON")


def get_appointment(appointment_id):
    return fetch("Appointment", f"{APPOINTMENT_SERVICE_URL}/api/appointments/{appointment_id}",
                 f"Appointment {appointment_id} not found")


def get_patient(patient_id):
    return fetch("Patient", f"{PATIENT_SERVICE_URL}/api/patients/{patient_id}",
                 f"Patient {patient_id} not found")


def get_doctor(doctor_id):
    return fetch("Doctor", f"{DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
                 f"Doctor {doctor_id} not found")


def get_slot(slot_id):
    return fetch("Doctor", f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}",
                 f"Slot {slot_id} not found")


def get_invoice(appointment_id):
    return fetch("Billing", f"{BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}",
                 f"No invoice for appointment {appointment_id}")
