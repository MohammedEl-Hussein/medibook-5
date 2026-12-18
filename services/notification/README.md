# Notification Service (port 5005) - MediBook-5

Owns one table: `notification_log`. Migration version table: `alembic_version_notification`.

## Run

```bash
cd services/notification
python -m venv venv
venv\Scripts\activate           
pip install -r requirements.txt
copy .env.example .env           # then put your MySQL password in .env
flask db upgrade                 # creates notification_log in clinic_system
python app.py                    # http://localhost:5005/health
```

## Endpoints

| Method | Path | Phase | Returns |
|---|---|---|---|
| GET | /health | 1 | `{"service": "notification", "status": "UP"}` |
| POST | /api/notifications/send | 2 | 201 `{"logged": 2}` |
| GET | /api/notifications?patient_id=3 | 2 | that patient's messages, newest first |

Every error uses the team format: `{"error": {"code": "...", "message": "..."}}`.

## POST /api/notifications/send

Body: {"appointment_id": 15, "type": "CONFIRMED"}. Types: CONFIRMED, CANCELLED, COMPLETED, RESCHEDULED (F2).

1.Calls Appointment GET /api/appointments/{id} for patient_id, doctor_id, slot_id.
2.Calls Patient GET /api/patients/{id} for name, email and phone.
3.Calls Doctor & Schedule twice: GET /api/doctors/{id} and GET /api/slots/{id}.
4.For CONFIRMED only, calls Billing GET /api/billing/invoices/{appointment_id} for the total.
5.Prints the EMAIL and the SMS to the console and saves 2 rows in notification_log.
Status	When
201	{"logged": 2}
400	missing/invalid appointment_id or type
404	appointment, patient, doctor, slot or invoice not found
503	another service is down, too slow (timeout=3) or sent unexpected data; or MySQL is down

Console example (T = 5):

EMAIL TO: mona@example.com
Subject: [MediBook-5] Appointment #1 confirmed
Body: Dear Mona, your appointment with Dr. Mona Khaled is on 2026-12-27 at 10:30, room A-101. Amount due: 145.00 EGP.
SMS TO: 01123456789 | MediBook-5: Appt #1 confirmed 2026-12-27 10:30. Pay 145.00 EGP.

Appointment saves the appointment before calling /send, because we call Appointment back.

## Phase 3: cancel, complete and reschedule

Appointment changes the appointment first, then calls `/send`:

| Appointment endpoint | Type sent | Our message uses |
|---|---|---|
| `PUT /api/appointments/{id}/cancel` | `CANCELLED` | the released slot's date and time |
| `PUT /api/appointments/{id}/complete` | `COMPLETED` | the visit date |
| `PUT /api/appointments/{id}/reschedule` (F2) | `RESCHEDULED` | the **new** slot, already saved by Appointment |

Billing is only called for `CONFIRMED`, so a cancelled invoice never blocks a notification.
If we are down, Appointment still finishes the change and answers `"notification": "FAILED"`.

## Postman

`postman/notification.postman_collection.json`: 24 requests, 53 tests, error cases included.
It covers Phase 1, Phase 2 and the Phase 3 flows through Appointment. Run it with all 5 services
up and the seed data loaded; it picks free slots by itself, so it can be run again and again.

## Files

| File | Job |
|---|---|
| models.py | `NotificationLog` class = the `notification_log` table |
| extensions.py | creates `db` and `migrate` |
| config.py | T = 5, clinic name, service URLs, DB settings (password from `.env`) |
| errors.py | one JSON error format, no HTML error pages |
|clients.py | 	the only place that calls other services (timeout=3, 503 on failure) | 
|messages.py | builds the EMAIL and SMS text for each type|
| resources.py | the endpoints |
| app.py | `create_app()`: config, database, routes, CORS |
| migrations/ | created by `flask db init`; history of table changes |

Note: `app.py` filters migrations to our own tables only, because all services share
`clinic_system` and Alembic would otherwise try to drop the other services' tables.
