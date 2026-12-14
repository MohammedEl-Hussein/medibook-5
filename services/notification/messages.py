"""messages.py - builds the EMAIL and SMS text for each notification type.

CONFIRMED follows the exact example in section 5.5 of the project PDF.
The other types use the same style.
"""
from config import CLINIC_NAME


def build_messages(notification_type, appointment_id, patient, doctor, slot, total=None):
    """Return (email_subject, email_body, sms_text)."""
    first_name = patient["name"].split()[0]
    doctor_name = doctor["name"]
    room = doctor["room"]
    day = slot["slot_date"]
    at = slot["start_time"]
    appt = f"Appointment #{appointment_id}"
    short = f"{CLINIC_NAME}: Appt #{appointment_id}"

    if notification_type == "CONFIRMED":
        amount = f"{total:.2f}"
        return (
            f"[{CLINIC_NAME}] {appt} confirmed",
            f"Dear {first_name}, your appointment with {doctor_name} is on {day} at {at}, "
            f"room {room}. Amount due: {amount} EGP.",
            f"{short} confirmed {day} {at}. Pay {amount} EGP.",
        )

    if notification_type == "CANCELLED":
        return (
            f"[{CLINIC_NAME}] {appt} cancelled",
            f"Dear {first_name}, your appointment with {doctor_name} on {day} at {at} "
            f"has been cancelled.",
            f"{short} cancelled {day} {at}.",
        )

    if notification_type == "COMPLETED":
        return (
            f"[{CLINIC_NAME}] {appt} completed",
            f"Dear {first_name}, thank you for your visit with {doctor_name} on {day}. "
            f"Your appointment is now completed.",
            f"{short} completed. Thank you for your visit.",
        )

    # RESCHEDULED (optional F2): the slot passed in is already the NEW slot
    return (
        f"[{CLINIC_NAME}] {appt} rescheduled",
        f"Dear {first_name}, your appointment with {doctor_name} has been moved to {day} "
        f"at {at}, room {room}.",
        f"{short} rescheduled to {day} {at}.",
    )
