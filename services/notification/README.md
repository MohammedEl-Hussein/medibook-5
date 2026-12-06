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

## Files

| File | Job |
|---|---|
| models.py | `NotificationLog` class = the `notification_log` table |
| extensions.py | creates `db` and `migrate` |
| config.py | T = 5, clinic name, service URLs, DB settings (password from `.env`) |
| errors.py | one JSON error format, no HTML error pages |
| resources.py | the endpoints |
| app.py | `create_app()`: config, database, routes, CORS |
| migrations/ | created by `flask db init`; history of table changes |

Note: `app.py` filters migrations to our own tables only, because all services share
`clinic_system` and Alembic would otherwise try to drop the other services' tables.
