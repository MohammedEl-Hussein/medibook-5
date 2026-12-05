import requests

from config import PORT

BASE = f"http://localhost:{PORT}"

PATIENTS = [
    {"name": "Sara Ahmed", "email": "sara@example.com", "phone": "01098765432", "password": "secret123"},
    {"name": "Omar Hassan", "email": "omar@example.com", "phone": "01012345678", "password": "secret123", "insurance_plan_code": "BASIC"},
    {"name": "Mona Ali", "email": "mona@example.com", "phone": "01123456789", "password": "secret123", "insurance_plan_code": "GOLD"},
]

for p in PATIENTS:
    try:
        r = requests.post(f"{BASE}/api/patients/register", json=p, timeout=5)
    except requests.exceptions.RequestException as exc:
        raise SystemExit(f"Patient Service is not reachable at {BASE}: {exc}")
    if r.status_code == 201:
        print(f"created  {p['email']} -> patient_id {r.json()['patient_id']}")
    elif r.status_code == 409:
        print(f"exists   {p['email']}")
    else:
        print(f"FAILED   {p['email']} -> {r.status_code} {r.text.strip()}")