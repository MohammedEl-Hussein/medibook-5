from flask import Flask
from flask_cors import CORS

from config import SERVICE_NAME, SERVICE_PORT, Config
from errors import JsonErrorApi, register_app_error_handlers
from extensions import db, migrate
from resources import HealthResource, NotificationListResource, SendNotificationResource


def include_own_tables_only(obj, name, type_, reflected, compare_to):
    """All 5 services share ONE database (clinic_system).

    Without this filter, `flask db migrate` sees the other services' tables
    (doctors, patients, invoices, ...) and writes drop_table() for them!
    We only let Alembic look at tables defined in OUR models.py.
    """
    if type_ == "table":
        return name in db.metadata.tables
    return True


def create_app(config_class=Config):
    app = Flask(__name__)

    # 1. Config
    app.config.from_object(config_class)

    # 2. Database + migrations (own version table)
    db.init_app(app)
    import models  # noqa: F401  (registers NotificationLog with SQLAlchemy) 
    migrate.init_app(
        app,
        db,
        version_table=f"alembic_version_{SERVICE_NAME}",
        include_object=include_own_tables_only,
        compare_type=True,
    )

    # 3. Routes
    api = JsonErrorApi(app, catch_all_404s=True)
    api.add_resource(HealthResource, "/health")
    api.add_resource(SendNotificationResource, "/api/notifications/send")
    api.add_resource(NotificationListResource, "/api/notifications")
    register_app_error_handlers(app)

    # 4. CORS
    CORS(app)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=SERVICE_PORT, debug=True)
