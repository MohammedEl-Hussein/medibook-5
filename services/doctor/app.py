from flask import Flask
from extensions import db, migrate
from errors import JsonApi, handle_any_error
from config import Config, PORT
from resources import (
    HealthResource, DoctorListResource, DoctorResource,
    DoctorSlotsResource, SlotResource, SlotReserveResource, SlotReleaseResource,
)

OWNED_TABLES = {"doctors", "slots"}

def include_object(obj, name, type_, reflected, compare_to):
    """All 5 services share ONE database. Without this filter, `flask db migrate`
    would see the other services' tables and try to DROP them."""
    if type_ == "table":
        return name in OWNED_TABLES
    return True


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(
        app, db,
        version_table="alembic_version_doctor",   # own migration table
        include_object=include_object,
    )

    api = JsonApi(app)
    api.add_resource(HealthResource,         "/health")
    api.add_resource(DoctorListResource,     "/api/doctors")
    api.add_resource(DoctorResource,         "/api/doctors/<int:doctor_id>")
    api.add_resource(DoctorSlotsResource,    "/api/doctors/<int:doctor_id>/slots")
    api.add_resource(SlotResource,           "/api/slots/<int:slot_id>")
    api.add_resource(SlotReserveResource,    "/api/slots/<int:slot_id>/reserve")
    api.add_resource(SlotReleaseResource,    "/api/slots/<int:slot_id>/release")

    # unknown URLs, wrong methods, crashes -> JSON error format, never HTML
    app.register_error_handler(Exception, handle_any_error)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=PORT, debug=True)