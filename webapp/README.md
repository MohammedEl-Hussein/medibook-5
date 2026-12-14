# MediBook-5 Web Application — Phase 1 & 2 (`webapp/`)

Java JSP + Jakarta Servlets web application (port `8080`, Apache Tomcat 10.x) for **MediBook-5** (IS434 Service-Oriented Architecture, Phases 1 & 2).

## Pages & Servlets
| Phase | JSP Page | Servlet | Microservice Endpoint |
|---|---|---|---|
| 1 | `register.jsp` | `RegisterServlet` (`/register`) | Patient Service `POST /api/patients/register` |
| 1 | `login.jsp` | `LoginServlet` (`/login`), `LogoutServlet` (`/logout`) | Patient Service `POST /api/patients/login` |
| 1 | `index.jsp` | `DoctorServlet` (`/doctors`) | Doctor & Schedule Service `GET /api/doctors?specialty=...` |
| 1 | `slots.jsp` | `SlotServlet` (`/slots`) | Doctor & Schedule Service `GET /api/doctors/{id}` & `/slots?date=...` |
| 2 | `book.jsp` | `QuoteServlet` (`/quote`) | Doctor + Billing Service `POST /api/billing/quote` |
| 2 | `confirmation.jsp` | `BookServlet` (`/book`) | Appointment Service `POST /api/appointments/book` |

## Configuration
Team number (`T = 5` -> `MediBook-5`) and microservice URLs live in one place:
- `src/main/resources/config.properties`
- `src/main/java/com/medibook/config/AppConfig.java`

---

## How to Run

> Make sure the Flask backend services are running first (`doctor :5002`, `billing :5003`, `patient :5004`). See the root `../README.md` for full MySQL + Flask setup.

### Option 1 — Apache Tomcat 10.x (Command Line)
1. Build the WAR package:
   ```powershell
   cd webapp
   mvn clean package
   ```
   *(If `mvn` is not in PATH on Windows with IntelliJ installed, run `& "C:\Program Files\JetBrains\IntelliJ IDEA 2026.1.2\plugins\maven\lib\maven3\bin\mvn.cmd" clean package`.)*
2. Copy `webapp/target/medibook-5.war` into `<TOMCAT_10_HOME>/webapps/`.
3. Start Tomcat 10.x:
   - **Windows:** `<TOMCAT_10_HOME>\bin\startup.bat`
   - **macOS / Linux:** `<TOMCAT_10_HOME>/bin/startup.sh`
4. Open **`http://localhost:8080/medibook-5/`** in your browser.

### Option 2 — IntelliJ IDEA
1. Open `webapp/pom.xml` as a Maven project.
2. Go to **Run -> Edit Configurations -> `+` -> Tomcat Server -> Local**.
3. Select your **Apache Tomcat 10.x** installation and set HTTP port to `8080`.
4. Under the **Deployment** tab, click **`+` -> Artifact... -> `medibook-5:war exploded`**.
5. Click **Run** and open `http://localhost:8080/medibook-5/` (or `http://localhost:8080/` if Application Context is `/`).

### Option 3 — NetBeans / Eclipse
1. Import `webapp/` as an **Existing Maven Project**.
2. Configure **Apache Tomcat 10.x** on port `8080`.
3. Run the project on the Tomcat 10.x server.

## Quick Test Accounts (after running `services/patient/seed.py`)
- `sara@example.com` / `secret123` (no insurance)
- `omar@example.com` / `secret123` (`BASIC`)
- `mona@example.com` / `secret123` (`GOLD`)
