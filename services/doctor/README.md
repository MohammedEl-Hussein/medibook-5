# Doctor & Schedule Service (Member 2) — port 5002

Owns the tables `doctors` and `slots`. Calls **no** other service.
Stack: Flask + Flask-RESTful + Flask-SQLAlchemy + Flask-Migrate (Lab 08 approach), MySQL `clinic_system`.

## Run
```bash
cd services/doctor
pip install -r requirements.txt
set FLASK_APP=app.py            # PowerShell: $env:FLASK_APP="app.py"
flask db upgrade                # creates doctors + slots (version table: alembic_version_doctor)
python seed.py                  # 5 doctors + 20 slots (2026-12-27 / 2026-12-28)
python app.py                   # http://127.0.0.1:5002
python test_contract.py         # 29 automatic checks (service must be running)
```

## Endpoints
| Method | Path | Success | Errors |
|---|---|---|---|
| GET | `/health` | `{"service":"doctor","status":"UP"}` | – |
| GET | `/api/doctors?specialty=ENT` | list of doctors | – |
| GET | `/api/doctors/{id}` | doctor | 404 NOT_FOUND |
| GET | `/api/doctors/{id}/slots?date=YYYY-MM-DD&status=AVAILABLE\|BOOKED\|ALL` | slots sorted by date, time (default: AVAILABLE only) | 404, 400 VALIDATION_ERROR |
| GET | `/api/slots/{id}` | slot | 404 |
| PUT | `/api/slots/{id}/reserve` | slot, status BOOKED | 404, 409 SLOT_NOT_AVAILABLE |
| PUT | `/api/slots/{id}/release` | slot, status AVAILABLE | 404, 409 INVALID_STATUS |

Doctor JSON: `{"doctor_id":1,"name":"Dr. Mona Khaled","specialty":"Cardiology","consultation_fee":600.0,"room":"A-101"}`
Slot JSON: `{"slot_id":1,"doctor_id":1,"slot_date":"2026-12-27","start_time":"10:00","status":"AVAILABLE"}`

## Design notes
- **Atomic reserve:** one statement `UPDATE slots SET status='BOOKED' WHERE slot_id=? AND status='AVAILABLE'`, then `rowcount`. 0 rows → 404 if the slot does not exist, otherwise 409. No read-then-write, so two simultaneous bookings cannot both win (tested with 10 parallel requests: one 200, nine 409).
- **Release** is the mirror image (`WHERE status='BOOKED'`), so releasing a free slot gives 409 INVALID_STATUS.
- **Type conversion:** `Decimal → float`, `date → YYYY-MM-DD`, `time → HH:MM` in `models.to_dict()`.
- **Errors:** every error (including unknown URL, wrong method, crash) is JSON `{"error":{"code","message"}}`. If MySQL is down the service answers `503 SERVICE_UNAVAILABLE`.
- Only `doctors` and `slots` are touched; `include_object` in `app.py` stops Alembic from seeing other services' tables.

## Who calls this service
| Caller | Calls | Used for |
|---|---|---|
| Appointment | `GET /api/slots/{id}`, `GET /api/doctors/{id}`, `PUT .../reserve`, `PUT .../release` | booking, cancel (slot becomes AVAILABLE again), reschedule (F2), compensation, F1 dashboard (reads each appointment's slot date/time) |
| Billing | `GET /api/doctors/{id}` | `consultation_fee` for quote and invoice |
| Notification | `GET /api/doctors/{id}`, `GET /api/slots/{id}` | doctor name/room, slot date/time in the messages |
| Web app | `GET /api/doctors`, `/api/doctors/{id}`, `/api/doctors/{id}/slots`, `/api/slots/{id}` | doctors page, slots page, booking summary, reschedule page |
