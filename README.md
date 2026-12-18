# MediBook-5 — Clinic Appointment System

IS434 Service-Oriented Architecture team project (**Team 5 — `MediBook-5`**).

---

## Repo Link: https://github.com/MohammedEl-Hussein/medibook-5

## Team Parameters (`T = 5`)

| Parameter                   | Formula         | Value                |
| --------------------------- | --------------- | -------------------- |
| Clinic Name                 | `MediBook-T`    | `MediBook-5`         |
| Booking Fee (never insured) | `20 + T`        | `25.00 EGP`          |
| Loyalty Threshold           | `3 + (T mod 3)` | `5` completed visits |
| Loyalty Discount            | Fixed           | `10%`                |

## Team Members & Ownership

| Member   | Name               | Student ID | Owns                          | Port   | Owned MySQL Table(s)          |
| -------- | ------------------ | ---------- | ----------------------------- | ------ | ----------------------------- |
| Member 1 | Zeyad Ahmed        | `20230148` | Appointment Service           | `5001` | `appointments`                |
| Member 2 | MohammedEl-Hussein | `20230323` | Doctor & Schedule Service     | `5002` | `doctors`, `slots`            |
| Member 3 | Farida Ahmed       | `20231121` | Billing Service               | `5003` | `insurance_plans`, `invoices` |
| Member 4 | Mohamed Wael       | `20230360` | Patient Service               | `5004` | `patients`                    |
| Member 5 | Malak Khaled       | `20231171` | Notification Service          | `5005` | `notification_log`            |
| Member 6 | Sherif Ahmed       | `20230190` | JSP / Jakarta Servlet Web App | `8080` | _(none — calls REST APIs)_    |

## Database Approach

Our team uses the (`Flask-SQLAlchemy`, `Flask-Migrate`, `Flask-RESTful`, and `seed.py` scripts):

- All 5 services share one MySQL 8.0 database (`clinic_system`), while each service reads/writes **only** its own tables.
- Each service manages its own migration version table (`alembic_version_appointment`, `alembic_version_doctor`, `alembic_version_billing`, `alembic_version_patient`, `alembic_version_notification`).
- Instead of `database/schema.sql` and `database/sample_data.sql`, each service provides `models.py`, a `migrations/` folder and (where needed) `seed.py`.
- Every error across all services uses one JSON format: `{"error": {"code": "...", "message": "..."}}`.
- Every call between services uses `timeout=3`; if a dependency is down the caller answers `503 SERVICE_UNAVAILABLE`.

---

## Appointment Service

Port `5001` · owns the table `appointments` (migration version table `alembic_version_appointment`).
This is the **orchestrator**: it books, cancels, completes and reschedules appointments by calling Patient (5004),
Doctor & Schedule (5002), Billing (5003) and Notification (5005). It never reads another service's tables.
Team parameters (T = 5): clinic name MediBook-5, booking fee 25 EGP, loyalty threshold 5 visits.

### Run

```powershell
cd services\appointment
flask --app app db upgrade       # creates the appointments table in clinic_system
python app.py                    # http://127.0.0.1:5001/health
```

Start Doctor (5002), Patient (5004), Billing (5003) and Notification (5005) first, otherwise booking answers 503.

### Endpoints

| Method | Path                                            | Result                                                                                     | Errors                                  |
| ------ | ----------------------------------------------- | ------------------------------------------------------------------------------------------ | --------------------------------------- |
| GET    | `/health`                                       | `{"service":"appointment","status":"UP"}`                                                  | –                                       |
| POST   | `/api/appointments/book`                        | 201 booking response                                                                       | 400, 404, 409 `SLOT_NOT_AVAILABLE`, 503 |
| GET    | `/api/appointments/{id}`                        | one appointment                                                                            | 404                                     |
| GET    | `/api/appointments?patient_id=3`                | that patient's appointments, newest first                                                  | 400                                     |
| GET    | `/api/appointments?doctor_id=1&date=2026-12-27` | F1: that doctor's appointments on that day, with `patient_name`, `slot_date`, `start_time` | 400, 503                                |
| PUT    | `/api/appointments/{id}/cancel`                 | 200, status CANCELLED, plus notification                                                   | 404, 409 `INVALID_STATUS`, 503          |
| PUT    | `/api/appointments/{id}/complete`               | 200, status COMPLETED, plus notification                                                   | 404, 409 `INVALID_STATUS`, 503          |
| PUT    | `/api/appointments/{id}/reschedule`             | F2 (bonus): body `{"new_slot_id": 2}`, 200                                                 | 400, 404, 409, 503                      |

Every error uses the team format `{"error": {"code": "...", "message": "..."}}`. If another service is down or slower than
3 seconds, the answer is `503 SERVICE_UNAVAILABLE` (never a crash, never an HTML page). If MySQL is down, also 503.

### Book (`POST /api/appointments/book`)

Body: `{"patient_id": 1, "doctor_id": 1, "slot_id": 1, "reason": "Checkup"}`

1. Validates the body (positive integer IDs, reason present) — 400.
2. Calls Patient `GET /api/patients/{id}` — 404 if not found.
3. Calls Doctor `GET /api/slots/{id}` — 404 if not found, 400 if the slot belongs to another doctor.
4. Calls Doctor `PUT /api/slots/{id}/reserve` — 409 `SLOT_NOT_AVAILABLE` if already booked.
5. Saves the appointment as CONFIRMED (saved **before** Notification is called, because Notification calls us back).
6. Calls Billing `POST /api/billing/invoices`. If it fails: cancels the invoice, releases the slot, sets the appointment to CANCELLED and returns 503.
7. Calls Notification `POST /api/notifications/send` (CONFIRMED). If it fails the booking still succeeds and the response has `"notification": "FAILED"`.
8. Returns 201 with the appointment, doctor, slot, invoice and notification status.

### Cancel, complete and reschedule

- **Cancel:** must be CONFIRMED; status becomes CANCELLED; releases the slot; cancels the invoice; notifies CANCELLED. If the Doctor or Billing call fails, the earlier steps are undone and the answer is 503.
- **Complete:** must be CONFIRMED; status becomes COMPLETED; calls Patient `PUT /api/patients/{id}/visits` (+1 completed visit, this is how a patient reaches the loyalty discount); notifies COMPLETED. If Patient is down the status is put back and the answer is 503.
- **Reschedule (F2):** must be CONFIRMED and the new slot must belong to the same doctor. Reserves the new slot first, then releases the old one, then updates the appointment, then notifies RESCHEDULED. The invoice does not change. If a step fails, the earlier steps are undone.
- **F1 (doctor dashboard):** `GET /api/appointments?doctor_id=&date=` plus `doctor.jsp`. The appointments table has no date column, so the service reads each appointment's slot from the Doctor service and keeps the ones on that date.
- Status changes use one atomic `UPDATE ... WHERE status = 'CONFIRMED'` and check the row count, so two requests cannot cancel or complete the same appointment twice.

### Files

| File            | Job                                                                              |
| --------------- | -------------------------------------------------------------------------------- |
| `app.py`        | `create_app()`: config, database, routes, `/health`, CORS                        |
| `config.py`     | `T = 5`, service URLs, DB settings, timeout = 3                                  |
| `clients.py`    | `call()`: the only place that calls other services (`timeout=3`, 503 on failure) |
| `errors.py`     | one JSON error format, no HTML error pages, MySQL down = 503                     |
| `extensions.py` | creates `db` and `migrate`                                                       |
| `models.py`     | `Appointment` class = the `appointments` table                                   |
| `resources.py`  | the endpoints and the booking, cancel, complete and reschedule flows             |
| `migrations/`   | history of table changes                                                         |

`app.py` filters migrations to our own table only, because all services share `clinic_system` and Alembic would otherwise try to drop the other services' tables.

### Tests

Postman collection: `postman/appointment.postman_collection.json` (success and error case for every endpoint).

---

## Doctor & Schedule Service

Port `5002` · owns the tables `doctors` and `slots` · calls **no** other service.
Stack: Flask + Flask-RESTful + Flask-SQLAlchemy + Flask-Migrate, MySQL `clinic_system`.

### Endpoints

| Method | Path                                      | Success                                                    | Errors                        |
| ------ | ----------------------------------------- | ---------------------------------------------------------- | ----------------------------- |
| GET    | `/health`                                 | `{"service":"doctor","status":"UP"}`                       | –                             |
| GET    | `/api/doctors?specialty=ENT`              | list of doctors (`specialty` optional)                     | –                             |
| GET    | `/api/doctors/{id}`                       | one doctor                                                 | 404 `NOT_FOUND`               |
| GET    | `/api/doctors/{id}/slots?date=YYYY-MM-DD` | AVAILABLE slots, sorted by date and time (`date` optional) | 404, 400 `VALIDATION_ERROR`   |
| GET    | `/api/slots/{id}`                         | one slot with its status                                   | 404 `NOT_FOUND`               |
| PUT    | `/api/slots/{id}/reserve`                 | slot becomes `BOOKED`                                      | 404, 409 `SLOT_NOT_AVAILABLE` |
| PUT    | `/api/slots/{id}/release`                 | slot becomes `AVAILABLE`                                   | 404, 409 `INVALID_STATUS`     |

- Doctor JSON: `{"doctor_id":1,"name":"Dr. Mona Khaled","specialty":"Cardiology","consultation_fee":600.0,"room":"A-101"}`
- Slot JSON: `{"slot_id":1,"doctor_id":1,"slot_date":"2026-12-27","start_time":"10:00","status":"AVAILABLE"}`
- Extra (not required by the assignment): `GET /api/doctors/{id}/slots?status=BOOKED|ALL` is a spare filter. The F1 dashboard does not need it, because the Appointment service reads each appointment's slot through `GET /api/slots/{id}`.

### Design notes

- **Atomic reserve:** one statement, `UPDATE slots SET status='BOOKED' WHERE slot_id=? AND status='AVAILABLE'`, then a check of `rowcount`. 0 rows means 404 if the slot does not exist, otherwise 409. There is no read-then-write, so two simultaneous bookings cannot both succeed (tested with 10 parallel requests: exactly one 200, nine 409).
- **Release** is the mirror image (`WHERE status='BOOKED'`): releasing a free slot returns 409 `INVALID_STATUS`.
- **Type conversion:** `Decimal -> float`, `date -> YYYY-MM-DD`, `time -> HH:MM` in `models.py` (`to_dict()`).
- **Errors:** every error (including unknown URL, wrong HTTP method and unexpected crashes) is JSON in the standard format, never HTML. If MySQL is down the service answers `503 SERVICE_UNAVAILABLE`.
- **Table ownership:** only `doctors` and `slots` are touched. `include_object` in `app.py` stops Alembic from seeing (and dropping) the other services' tables.

### Who calls the Doctor service

| Caller       | Calls                                                                                 | Used for                                                                                                                             |
| ------------ | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Appointment  | `GET /api/slots/{id}`, `GET /api/doctors/{id}`, `PUT .../reserve`, `PUT .../release`  | booking, cancel (slot becomes AVAILABLE again), reschedule (F2), compensation, F1 dashboard (slot date and time of each appointment) |
| Billing      | `GET /api/doctors/{id}`                                                               | `consultation_fee` for the quote and the invoice                                                                                     |
| Notification | `GET /api/doctors/{id}`, `GET /api/slots/{id}`                                        | doctor name and room, slot date and time in the messages                                                                             |
| Web app      | `GET /api/doctors`, `/api/doctors/{id}`, `/api/doctors/{id}/slots`, `/api/slots/{id}` | doctors page, slots page, booking summary, reschedule page                                                                           |

### Run and test the Doctor service on its own

```powershell
cd services\doctor
$env:FLASK_APP = "app.py"
flask db upgrade          # creates doctors + slots (version table alembic_version_doctor)
python seed.py            # 5 doctors + 20 slots (2026-12-27 / 2026-12-28)
python app.py             # http://127.0.0.1:5002
python test_contract.py   # 29 automatic checks (service must be running)
```

---

## Billing Service

Port `5003` · owns the tables `insurance_plans` and `invoices` (migration version table `alembic_version_billing`).
Calculates what the patient pays and keeps the invoices. It calls Doctor (5002) for the consultation fee and
Patient (5004) for the insurance plan and completed visits, then reads the plan from its own table.
Team parameters (T = 5): booking fee 25 EGP, loyalty threshold 5 visits, loyalty discount 10%.

### Run

```powershell
cd services\billing
flask --app app db upgrade      # creates insurance_plans + invoices
python seed.py                  # adds BASIC, GOLD, STAFF
python app.py                   # http://127.0.0.1:5003/health
python test_pricing.py          # unit tests of the price maths (no services needed)
```

### Endpoints

| Method | Path                                            | Result                                                                                       | Errors                              |
| ------ | ----------------------------------------------- | -------------------------------------------------------------------------------------------- | ----------------------------------- |
| GET    | `/health`                                       | `{"service":"billing","status":"UP"}`                                                        | –                                   |
| GET    | `/api/billing/plans/{plan_code}`                | one insurance plan                                                                           | 404                                 |
| POST   | `/api/billing/quote`                            | body `patient_id`, `doctor_id`; returns the price breakdown, saves nothing                   | 400, 404, 503                       |
| POST   | `/api/billing/invoices`                         | body `appointment_id`, `patient_id`, `doctor_id`; same calculation, saved as an invoice, 201 | 400, 404, 409 `INVOICE_EXISTS`, 503 |
| GET    | `/api/billing/invoices/{appointment_id}`        | the invoice                                                                                  | 404                                 |
| PUT    | `/api/billing/invoices/{appointment_id}/cancel` | invoice status becomes CANCELLED                                                             | 404, 409 `INVALID_STATUS`           |

### Price rules (`pricing.py`)

1. `fee` = the doctor's consultation fee.
2. `loyalty_discount` = 10% of `fee` if `completed_visits >= 5`, otherwise 0.
3. `after_discount = fee - loyalty_discount`.
4. `insurance_covered = after_discount * coverage_percent / 100`, but never more than the plan's `max_coverage`. It is 0 if the patient has no plan.
5. `booking_fee = 25` (20 + T, never covered by insurance).
6. `total = after_discount - insurance_covered + booking_fee`.

All maths uses Python `Decimal`, rounded to 2 decimals (`ROUND_HALF_UP`).

Worked examples (T = 5):

- GOLD patient with 5 visits, Dr. Mona Khaled (600.00): discount 60.00, 80% of 540 = 432.00 (under the 500 cap), total = 540 − 432 + 25 = **133.00**.
- GOLD patient with 0 visits, Dr. Mona Khaled (600.00): 80% of 600 = 480.00, total = 600 − 480 + 25 = **145.00**.
- BASIC patient with 0 visits, Dr. Hany Fawzy (350.00): 50% of 350 = 175.00 (under the 200 cap), total = 350 − 175 + 25 = **200.00**.

### Design notes

- Each appointment has at most one invoice (`appointment_id` is UNIQUE); a second `POST /invoices` for the same appointment returns 409 `INVOICE_EXISTS`.
- Calls to Doctor and Patient use `timeout=3`; if either is down or sends unexpected data the answer is `503 SERVICE_UNAVAILABLE`. If MySQL is down, also 503.
- Cancelling an invoice that is already CANCELLED returns 409 `INVALID_STATUS`.

### Files

| File              | Job                                                                    |
| ----------------- | ---------------------------------------------------------------------- |
| `pricing.py`      | the price maths only                                                   |
| `clients.py`      | calls to Doctor and Patient (`timeout=3`, 503 on failure)              |
| `resources.py`    | the endpoints                                                          |
| `models.py`       | `InsurancePlan` and `Invoice` = the two tables                         |
| `config.py`       | `T`-based values (fee, threshold, discount), service URLs, DB settings |
| `seed.py`         | inserts the 3 insurance plans                                          |
| `test_pricing.py` | tests for `pricing.py`                                                 |
| `migrations/`     | history of table changes                                               |

### Tests

Postman collection: `postman/billing.postman_collection.json`.

---

## Patient Service

Port `5004` · owns the table `patients` (migration version table `alembic_version_patient`).
Manages patient accounts, login and visit history. It calls Billing (5003) to check that an insurance plan exists
and Appointment (5001) to list a patient's appointments. It never reads another service's tables.

### Endpoints

| Method | Path                              | Result                                                                         | Errors                                          |
| ------ | --------------------------------- | ------------------------------------------------------------------------------ | ----------------------------------------------- |
| GET    | `/health`                         | `{"service":"patient","status":"UP"}`                                          | –                                               |
| POST   | `/api/patients/register`          | 201 + the patient                                                              | 400 `VALIDATION_ERROR`, 409 `EMAIL_EXISTS`, 503 |
| POST   | `/api/patients/login`             | 200 `{"patient_id": 3, "name": "..."}`                                         | 400, 401 `INVALID_CREDENTIALS`                  |
| GET    | `/api/patients/{id}`              | id, name, email, phone, insurance_plan_code, completed_visits                  | 404                                             |
| GET    | `/api/patients/{id}/appointments` | profile + `appointments` list (from the Appointment service)                   | 404, 503                                        |
| PUT    | `/api/patients/{id}/visits`       | adds 1 to `completed_visits` (called by Appointment when a visit is completed) | 404                                             |

### Rules

- **Validation:** name not empty; email contains `@`; phone is 11 digits starting with `01`; password at least 6 characters. An empty `insurance_plan_code` means no insurance.
- **Insurance plan:** if a plan code is given, Billing `GET /api/billing/plans/{code}` is called. An unknown plan gives 400; Billing down gives 503. Registering without a plan does not need Billing.
- **Passwords** are stored with `generate_password_hash` and checked with `check_password_hash`. `password_hash` is never returned in any response. Emails are stored in lower case, so login is not case sensitive.
- **Visits** are incremented with one atomic `UPDATE ... SET completed_visits = completed_visits + 1`.
- **Errors** are always JSON in the team format. Calls to other services use `timeout=3`; if the other service is down the answer is `503 SERVICE_UNAVAILABLE`. If MySQL is down, also 503.

### Run

```powershell
cd services\patient
$env:FLASK_APP = "app.py"
flask db upgrade        # creates patients (version table alembic_version_patient)
python app.py           # http://127.0.0.1:5004/health
python seed.py          # 3 test patients (needs Billing running for BASIC and GOLD)
```

### Files

| File            | Job                                                          |
| --------------- | ------------------------------------------------------------ |
| `app.py`        | `create_app()`: config, database, routes                     |
| `config.py`     | `T = 5`, service URLs, timeout, DB settings                  |
| `errors.py`     | one JSON error format, no HTML error pages, MySQL down = 503 |
| `extensions.py` | creates `db` and `migrate`                                   |
| `models.py`     | `Patient` class = the `patients` table                       |
| `resources.py`  | the endpoints and the validation                             |
| `seed.py`       | registers the 3 test patients through the API                |
| `migrations/`   | history of table changes                                     |

### Tests

Postman collection: `postman/patient.postman_collection.json` (success and error case for every endpoint, including the 503 cases).

---

## Notification Service

Port `5005` · owns the table `notification_log` (migration version table `alembic_version_notification`).
Builds and "sends" messages to the patient. It simulates EMAIL and SMS by printing to the console, and logs every message.

### Run

```powershell
cd services\notification
copy .env.example .env           # then put your MySQL password in .env (DB_PASSWORD=...)
flask --app app db upgrade       # creates notification_log in clinic_system
python app.py                    # http://localhost:5005/health
```

### Endpoints

| Method | Path                              | Result                                       | Errors        |
| ------ | --------------------------------- | -------------------------------------------- | ------------- |
| GET    | `/health`                         | `{"service":"notification","status":"UP"}`   | –             |
| POST   | `/api/notifications/send`         | 201 `{"logged": 2}`                          | 400, 404, 503 |
| GET    | `/api/notifications?patient_id=3` | that patient's logged messages, newest first | 400           |

### Send (`POST /api/notifications/send`)

Body: `{"appointment_id": 15, "type": "CONFIRMED"}`. Types: `CONFIRMED`, `CANCELLED`, `COMPLETED`, `RESCHEDULED` (F2).

1. Calls Appointment `GET /api/appointments/{id}` for `patient_id`, `doctor_id` and `slot_id`.
2. Calls Patient `GET /api/patients/{id}` for the name, email and phone.
3. Calls Doctor & Schedule twice: `GET /api/doctors/{id}` (name, room) and `GET /api/slots/{id}` (date, time).
4. For `CONFIRMED` only, calls Billing `GET /api/billing/invoices/{appointment_id}` for the total.
5. Prints the EMAIL and the SMS to the console and saves 2 rows in `notification_log`.

| Status | When                                                                                      |
| ------ | ----------------------------------------------------------------------------------------- |
| 201    | `{"logged": 2}`                                                                           |
| 400    | missing or invalid `appointment_id` or `type`                                             |
| 404    | appointment, patient, doctor, slot or invoice not found                                   |
| 503    | another service is down, too slow (`timeout=3`) or sent unexpected data; or MySQL is down |

Console example (T = 5):

```text
EMAIL TO: mona@example.com
Subject: [MediBook-5] Appointment #1 confirmed
Body: Dear Mona, your appointment with Dr. Mona Khaled is on 2026-12-27 at 10:30, room A-101. Amount due: 145.00 EGP.
SMS TO: 01123456789 | MediBook-5: Appt #1 confirmed 2026-12-27 10:30. Pay 145.00 EGP.
```

Appointment saves the appointment **before** calling `/send`, because Notification calls Appointment back.

### Cancel, complete and reschedule

Appointment changes the appointment first, then calls `/send`:

| Appointment endpoint                         | Type sent     | The message uses                               |
| -------------------------------------------- | ------------- | ---------------------------------------------- |
| `PUT /api/appointments/{id}/cancel`          | `CANCELLED`   | the released slot's date and time              |
| `PUT /api/appointments/{id}/complete`        | `COMPLETED`   | the visit date                                 |
| `PUT /api/appointments/{id}/reschedule` (F2) | `RESCHEDULED` | the **new** slot, already saved by Appointment |

Billing is only called for `CONFIRMED`, so a cancelled invoice never blocks a notification.
If Notification is down, Appointment still finishes the change and answers `"notification": "FAILED"`.

### Files

| File            | Job                                                                    |
| --------------- | ---------------------------------------------------------------------- |
| `models.py`     | `NotificationLog` class = the `notification_log` table                 |
| `extensions.py` | creates `db` and `migrate`                                             |
| `config.py`     | `T = 5`, clinic name, service URLs, DB settings (password from `.env`) |
| `errors.py`     | one JSON error format, no HTML error pages                             |
| `clients.py`    | the only place that calls other services (`timeout=3`, 503 on failure) |
| `messages.py`   | builds the EMAIL and SMS text for each type                            |
| `resources.py`  | the endpoints                                                          |
| `app.py`        | `create_app()`: config, database, routes, CORS                         |
| `migrations/`   | history of table changes                                               |

`app.py` filters migrations to our own table only, because all services share `clinic_system`
and Alembic would otherwise try to drop the other services' tables.

### Tests

Postman collection: `postman/notification.postman_collection.json` (24 requests, 53 tests, error cases included). It covers
Phase 1, Phase 2 and the Phase 3 flows through Appointment. Run it with all 5 services up and the seed data loaded;
it picks free slots by itself, so it can be run again and again.

---

## Repository Structure

```text
medibook-5/
├── README.md
├── .gitignore
├── postman/                # one Postman collection per service
│   ├── appointment.postman_collection.json
│   ├── doctor.postman_collection.json
│   ├── billing.postman_collection.json
│   ├── patient.postman_collection.json
│   └── notification.postman_collection.json
├── services/
│   ├── appointment/        # Port 5001
│   ├── doctor/             # Port 5002
│   ├── billing/            # Port 5003
│   ├── patient/            # Port 5004
│   └── notification/       # Port 5005
└── webapp/                 # Port 8080 (Java 17, JSP, Jakarta Servlets, JSTL, Gson)
    ├── pom.xml
    └── src/main/
        ├── java/com/medibook/
        │   ├── client/     # ApiClient (java.net.http.HttpClient + Gson), ApiResponse
        │   ├── config/     # AppConfig (reads config.properties)
        │   ├── filter/     # AuthFilter (HttpSession guard)
        │   ├── model/      # Doctor, Slot, Patient, Quote, BookingConfirmation, AppointmentView
        │   └── servlet/    # Register, Login, Logout, Doctor, Slot, Quote, Book,
        │                   # MyAppointments, Cancel, Reschedule, DoctorDashboard, ServletHelper
        ├── resources/      # config.properties (T=5, service URLs, timeout)
        └── webapp/         # register, login, index, slots, book, confirmation,
                            # my-appointments, reschedule, doctor, error (.jsp), css/styles.css, WEB-INF/web.xml
```

---

## How to Run the Full System (Step-by-Step)

### Prerequisites

Make sure you have installed:

- **MySQL 8.0** running on `localhost:3306`
- **Python 3.8+**
- **Java JDK 17+**
- **Apache Tomcat 10.x** (Tomcat 10.1.x — must be **10.x** for `jakarta.servlet.*`, not Tomcat 9)
- **Maven** (or IntelliJ IDEA / NetBeans / Eclipse with built-in Maven)

---

### Step 1 — Create the MySQL Database & User (Run Once)

Open **MySQL Workbench** (or the MySQL CLI) as `root` and run:

```sql
CREATE DATABASE IF NOT EXISTS clinic_system;
CREATE USER IF NOT EXISTS 'clinic_user'@'localhost' IDENTIFIED BY 'medibook5';
GRANT ALL PRIVILEGES ON clinic_system.* TO 'clinic_user'@'localhost';
FLUSH PRIVILEGES;
```

---

### Step 2 — Install Python Dependencies

From the repository root (`medibook-5/`):

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install flask flask-sqlalchemy flask-migrate flask-restful flask-cors pymysql requests cryptography werkzeug python-dotenv
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install flask flask-sqlalchemy flask-migrate flask-restful flask-cors pymysql requests cryptography werkzeug python-dotenv
```

> Each service also has its own `requirements.txt` (`pip install -r services/<name>/requirements.txt`) if you prefer to install per service.

> **Database password:** the services connect as `clinic_user` with the password `medibook5` by default. To use a different password,
> set the `DATABASE_URL` environment variable (Appointment, Doctor, Billing, Patient) or `DB_PASSWORD` in `.env` (Notification).

> **Notification Service `.env` setup:** Copy `services/notification/.env.example` to `services/notification/.env` and set:
>
> ```env
> DB_PASSWORD=medibook5
> ```

---

### Step 3 — Run Database Migrations & Seed Doctors / Insurance Plans

With your virtual environment activated, run each service's migration once to create all tables in `clinic_system`:

**Windows (PowerShell):**

```powershell
foreach ($svc in @("doctor", "billing", "patient", "appointment", "notification")) {
    Set-Location "services\$svc"
    $env:FLASK_APP = "app.py"
    flask db upgrade
    Set-Location ..\..
}

# Seed 5 doctors + 20 available slots
python services\doctor\seed.py

# Seed 3 insurance plans (BASIC, GOLD, STAFF)
python services\billing\seed.py
```

**macOS / Linux:**

```bash
for svc in doctor billing patient appointment notification; do
    (cd "services/$svc" && FLASK_APP=app.py flask db upgrade)
done

python services/doctor/seed.py
python services/billing/seed.py
```

(The Notification Service reads its password from `services/notification/.env`, see Step 2.)

---

### Step 4 — Start All 5 Flask Microservices

Open **5 terminals** (with `venv` activated in each) and start every service:

| Terminal   | Service           | Port   | Command                                                                                                            |
| ---------- | ----------------- | ------ | ------------------------------------------------------------------------------------------------------------------ |
| Terminal 1 | Appointment       | `5001` | `cd services/appointment && python app.py`                                                                         |
| Terminal 2 | Doctor & Schedule | `5002` | `cd services/doctor && python app.py`                                                                              |
| Terminal 3 | Billing           | `5003` | `cd services/billing && python app.py`                                                                             |
| Terminal 4 | Patient           | `5004` | `cd services/patient && python app.py`                                                                             |
| Terminal 5 | Notification      | `5005` | `cd services/notification && python app.py` _(requires `services/notification/.env` with `DB_PASSWORD=medibook5`)_ |

**Verify all 5 services are UP** (open in browser or Postman):

- `http://localhost:5001/health` -> `{"service": "appointment", "status": "UP"}`
- `http://localhost:5002/health` -> `{"service": "doctor", "status": "UP"}`
- `http://localhost:5003/health` -> `{"service": "billing", "status": "UP"}`
- `http://localhost:5004/health` -> `{"service": "patient", "status": "UP"}`
- `http://localhost:5005/health` -> `{"service": "notification", "status": "UP"}`

---

### Step 5 — Seed the 3 Test Patients

With **Billing (`:5003`)** and **Patient (`:5004`)** running, run:

```powershell
cd services/patient
python seed.py
```

This creates 3 test patients through `POST /api/patients/register` (passwords are hashed automatically):

| Name        | Email              | Password    | Insurance Plan |
| ----------- | ------------------ | ----------- | -------------- |
| Sara Ahmed  | `sara@example.com` | `secret123` | None           |
| Omar Hassan | `omar@example.com` | `secret123` | `BASIC`        |
| Mona Ali    | `mona@example.com` | `secret123` | `GOLD`         |

---

### Step 6 — Build & Run the JSP Web Application (`webapp/`) on Port `8080`

Choose **either** Standalone Tomcat **or** IntelliJ IDEA:

#### Method A — Standalone Apache Tomcat 10.x (Command Line)

1. Build the WAR file:
    ```powershell
    cd webapp
    mvn clean package
    ```
    This produces `webapp/target/medibook-5.war`.
2. Copy `webapp/target/medibook-5.war` into your Tomcat 10.x `webapps/` folder (for example `C:\apache-tomcat-10.1.x\webapps\`).
3. Start Tomcat:
    - **Windows:** run `C:\apache-tomcat-10.1.x\bin\startup.bat`
    - **macOS / Linux:** run `bash /path/to/apache-tomcat-10.1.x/bin/startup.sh`
4. Open **`http://localhost:8080/medibook-5/`** in your browser.

#### Method B — IntelliJ IDEA

1. Open **`webapp/pom.xml`** in IntelliJ IDEA (_Open as Project_).
2. Go to **Run -> Edit Configurations -> `+` -> Tomcat Server -> Local**.
3. Click **Configure...** and select your **Apache Tomcat 10.x** folder.
4. Set **HTTP port** to `8080`.
5. Open the **Deployment** tab -> click **`+` -> Artifact...** -> select **`medibook-5:war exploded`**.
6. Set **Application context** to `/medibook-5` (or `/`).
7. Click **OK**, then press **Run** — IntelliJ opens the app in your browser automatically.

#### Method C — NetBeans or Eclipse

1. Import **`webapp/`** as an **Existing Maven Project**.
2. Attach an **Apache Tomcat 10.x** server configured on port `8080`.
3. Right-click the project -> **Run** (NetBeans) or **Run As -> Run on Server** (Eclipse).

---

### Step 7 — Test the Services with Postman (optional)

1. Open Postman -> **Import** and select the collection files in the `postman/` folder:
    - `postman/appointment.postman_collection.json`
    - `postman/doctor.postman_collection.json`
    - `postman/billing.postman_collection.json`
    - `postman/patient.postman_collection.json`
    - `postman/notification.postman_collection.json`
2. Click **Run collection** on each one. The Doctor collection reserves and releases slot 20, so it can be re-run.
3. Two requests in the Patient collection (Billing down, Appointment down) only pass while that service is stopped; run them on their own.

---

## Using the Web Application

1. Open `http://localhost:8080/medibook-5/` — unauthenticated visitors are automatically redirected to **`login.jsp`**.
2. Click **Create an account** (`register.jsp`) to register a new patient (choose `None`, `BASIC`, `GOLD`, or `STAFF`), **or** sign in on `login.jsp` using one of the seeded accounts above (e.g., `omar@example.com` / `secret123`).
3. Browse doctors on **`index.jsp`**, filter by specialty (e.g., `ENT`, `Cardiology`), and click **View Slots**.
4. View available slots grouped by date on **`slots.jsp`** and optionally filter by date (`2026-12-27` or `2026-12-28`).
5. Click a slot to open **`book.jsp`**: it shows the doctor, the slot and the price breakdown (consultation fee, loyalty discount, insurance, 25.00 EGP booking fee, total). Enter a reason and confirm.
6. **`confirmation.jsp`** shows the appointment number, doctor, room, date and time, total in EGP and the notification status.
7. Open **My Appointments** (`my-appointments.jsp`) to see all appointments with their status. Press **Cancel** on a CONFIRMED appointment: its slot becomes available again on `slots.jsp`. **Reschedule** (F2) moves a CONFIRMED appointment to another slot of the same doctor.
8. Open **`/doctor`** (`doctor.jsp`, F1): choose a doctor and a date, see that day's appointments with patient names, and press **Mark Completed**. This increases the patient's completed visits; from 5 visits the 10% loyalty discount applies.
9. Any service failure is shown on **`error.jsp`** with a friendly message (never a stack trace).
10. Click **Logout** to end the session.

---

## Troubleshooting

- **`Access denied for user 'clinic_user'@'localhost'`:** Re-run the SQL in Step 1, and make sure `services/notification/.env` contains `DB_PASSWORD=medibook5`.
- **JSP shows `"This service is temporarily unavailable, please try again"`:** One of the Flask services (`5001`–`5005`) is not running — check Step 4.
- **ClassNotFoundException / `jakarta.servlet` error in Tomcat:** You are using Tomcat 9 instead of **Tomcat 10.x**. Switch to Apache Tomcat 10.1.x.
- **A slot you expected is missing from `slots.jsp`:** it is BOOKED. Cancel its appointment, or reset the demo data in MySQL by clearing `notification_log`, `invoices` and `appointments`, then running `UPDATE slots SET status='AVAILABLE';`.
- **Changing service ports or team number:** Edit `webapp/src/main/resources/config.properties` (single config file for `T` and all service URLs) and rebuild the WAR. The Python services keep `T` in their `config.py`.
