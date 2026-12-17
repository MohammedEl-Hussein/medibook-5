# MediBook-5 — Clinic Appointment System

IS434 Service-Oriented Architecture team project (**Team 5 — `MediBook-5`**).

---
## Repo Link: https://github.com/MohammedEl-Hussein/medibook-5
## Team Parameters (`T = 5`)
| Parameter | Formula | Value |
|---|---|---|
| Clinic Name | `MediBook-T` | `MediBook-5` |
| Booking Fee (never insured) | `20 + T` | `25.00 EGP` |
| Loyalty Threshold | `3 + (T mod 3)` | `5` completed visits |
| Loyalty Discount | Fixed | `10%` |

## Team Members & Ownership

| Member | Name / GitHub | Student ID | Owns | Port | Owned MySQL Table(s) |
|---|---|---|---|---|---|
| Member 1 | Zeyad Ahmed | `20230148` | Appointment Service | `5001` | `appointments` |
| Member 2 | MohammedEl-Hussein | `20230323` | Doctor & Schedule Service | `5002` | `doctors`, `slots` |
| Member 3 | Farida_87 | `20231121` | Billing Service | `5003` | `insurance_plans`, `invoices` |
| Member 4 | mohamed-w4el | `20230360` | Patient Service | `5004` | `patients` |
| Member 5 | malakkhaled005 | `20231171` | Notification Service | `5005` | `notification_log` |
| Member 6 | sherifahmedeisa | `20230190` | JSP / Jakarta Servlet Web App | `8080` | *(none — calls REST APIs)* |

## Doctor & Schedule Service (Member 2)
- Endpoints: `/health`, `/api/doctors`, `/api/doctors/{id}`, `/api/doctors/{id}/slots`,
  `/api/slots/{id}`, `/api/slots/{id}/reserve`, `/api/slots/{id}/release`.
- `GET /api/doctors/{id}/slots` returns AVAILABLE slots by default. Optional `?status=BOOKED|ALL`
  is used by the Appointment service for the doctor dashboard (F1). Optional `?date=YYYY-MM-DD`.
- Reserve and release are single atomic `UPDATE ... WHERE status=...` statements (no race condition).
- If MySQL is down the service answers `503 SERVICE_UNAVAILABLE` in the standard JSON error format.
- Automatic test: `cd services/doctor && python test_contract.py` (29 checks, service must be running).
- F1 (doctor dashboard): `GET /api/appointments?doctor_id=&date=` (Appointment service) + `doctor.jsp`.
- F2 (reschedule): `PUT /api/appointments/{id}/reschedule` reserves the new slot first, then releases
  the old one, then updates the appointment, then notifies (RESCHEDULED). Every step is undone if a later one fails.

## Database Approach (Lab 08 Approach)
Our team uses the **Optional Lab 08 approach** (`Flask-SQLAlchemy`, `Flask-Migrate`, `Flask-RESTful`, and `seed.py` scripts):
- All 5 services share one MySQL 8.0 database (`clinic_system`), while each service reads/writes **only** its own tables.
- Each service manages its own migration version table (`alembic_version_appointment`, `alembic_version_doctor`, `alembic_version_billing`, `alembic_version_patient`, `alembic_version_notification`).
- Every error across all services uses one JSON format: `{"error": {"code": "...", "message": "..."}}`.

## Repository Structure
```text
medibook-5/
├── README.md
├── .gitignore
├── services/
│   ├── appointment/        # Port 5001
│   ├── doctor/             # Port 5002
│   ├── billing/            # Port 5003
│   ├── patient/            # Port 5004
│   └── notification/       # Port 5005
└── webapp/                 # Port 8080 (Java 17, JSP, Jakarta Servlets, JSTL, Gson)
    ├── pom.xml
    ├── README.md
    └── src/main/
        ├── java/com/medibook/
        │   ├── client/     # ApiClient (java.net.http.HttpClient + Gson), ApiResponse
        │   ├── config/     # AppConfig (reads config.properties)
        │   ├── filter/     # AuthFilter (HttpSession guard)
        │   ├── model/      # Doctor, Slot
        │   └── servlet/    # RegisterServlet, LoginServlet, LogoutServlet, DoctorServlet, SlotServlet
        ├── resources/      # config.properties (T=5, service URLs, timeout)
        └── webapp/         # register.jsp, login.jsp, index.jsp, slots.jsp, css/styles.css, WEB-INF/web.xml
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

> **Notification Service `.env` setup:** Copy `services/notification/.env.example` to `services/notification/.env` and set:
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
    $env:DB_PASSWORD = "medibook5"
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
    (cd "services/$svc" && FLASK_APP=app.py DB_PASSWORD=medibook5 flask db upgrade)
done

python services/doctor/seed.py
python services/billing/seed.py
```

---

### Step 4 — Start All 5 Flask Microservices
Open **5 terminals** (with `venv` activated in each) and start every service:

| Terminal | Service | Port | Command |
|---|---|---|---|
| Terminal 1 | Appointment | `5001` | `cd services/appointment && python app.py` |
| Terminal 2 | Doctor & Schedule | `5002` | `cd services/doctor && python app.py` |
| Terminal 3 | Billing | `5003` | `cd services/billing && python app.py` |
| Terminal 4 | Patient | `5004` | `cd services/patient && python app.py` |
| Terminal 5 | Notification | `5005` | `cd services/notification && python app.py` *(requires `services/notification/.env` with `DB_PASSWORD=medibook5`)* |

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

| Name | Email | Password | Insurance Plan |
|---|---|---|---|
| Sara Ahmed | `sara@example.com` | `secret123` | None |
| Omar Hassan | `omar@example.com` | `secret123` | `BASIC` |
| Mona Ali | `mona@example.com` | `secret123` | `GOLD` |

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
1. Open **`webapp/pom.xml`** in IntelliJ IDEA (*Open as Project*).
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

## Using the Phase 1 Web Application
1. Open `http://localhost:8080/medibook-5/` — unauthenticated visitors are automatically redirected to **`login.jsp`**.
2. Click **Create an account** (`register.jsp`) to register a new patient (choose `None`, `BASIC`, `GOLD`, or `STAFF`), **or** sign in on `login.jsp` using one of the seeded accounts above (e.g., `omar@example.com` / `secret123`).
3. Browse doctors on **`index.jsp`**, filter by specialty (e.g., `ENT`, `Cardiology`), and click **View Slots**.
4. View available slots grouped by date on **`slots.jsp`** and optionally filter by date (`2026-12-27` or `2026-12-28`).
5. Click **Logout** to end the session.

---

## Troubleshooting
- **`Access denied for user 'clinic_user'@'localhost'`:** Re-run the SQL in Step 1, and make sure `services/notification/.env` contains `DB_PASSWORD=medibook5`.
- **JSP shows `"This service is temporarily unavailable, please try again"`:** One of the Flask services (`5002`, `5003`, or `5004`) is not running — check Step 4.
- **ClassNotFoundException / `jakarta.servlet` error in Tomcat:** You are using Tomcat 9 instead of **Tomcat 10.x**. Switch to Apache Tomcat 10.1.x.
- **Changing service ports or team number:** Edit `webapp/src/main/resources/config.properties` (single config file for `T` and all service URLs) and rebuild the WAR.
