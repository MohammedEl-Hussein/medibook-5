"""Billing's calls to OTHER services (ground rules 1 and 5):
we never read their tables, and every call has a timeout."""
import requests

from config import DOCTOR_SERVICE_URL, PATIENT_SERVICE_URL, REQUEST_TIMEOUT
from errors import ApiError


def _get_json(service, url, not_found_message):
    try:
        reply = requests.get(url, timeout=REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        # service down, refused connection, or slower than REQUEST_TIMEOUT
        raise ApiError(503, "SERVICE_UNAVAILABLE", f"{service} service is unavailable")

    if reply.status_code == 404:
        raise ApiError(404, "NOT_FOUND", not_found_message)
    if reply.status_code != 200:
        raise ApiError(503, "SERVICE_UNAVAILABLE",
                       f"{service} service returned an unexpected response")
    try:
        return reply.json()
    except ValueError:
        raise ApiError(503, "SERVICE_UNAVAILABLE",
                       f"{service} service returned an unreadable response")


def get_doctor(doctor_id):
    """Doctor & Schedule service -> dict with consultation_fee."""
    return _get_json("Doctor", f"{DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
                     f"Doctor {doctor_id} not found")


def get_patient(patient_id):
    """Patient service -> dict with insurance_plan_code and completed_visits."""
    return _get_json("Patient", f"{PATIENT_SERVICE_URL}/api/patients/{patient_id}",
                     f"Patient {patient_id} not found")
