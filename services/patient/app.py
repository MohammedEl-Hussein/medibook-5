from flask import Flask

from config import *
from errors import JsonApi, register_error_handlers
from extensions import db, migrate
from models import Patient
from resources import (Health, PatientDetail, PatientLogin, PatientRegister, PatientVisits, PatientAppointments)

def include_object(obj, name, type_, reflected, compare_to):
    if type_ == "table":
        return name in "patients"
    # indexes, columns, constraints: only if they belong to one of our tables
    table = getattr(obj, "table", None)
    if table is not None:
        return table.name in "patients"
    return True

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db, 
                     version_table="alembic_version_patient",
                     include_object=include_object,
    )

    register_error_handlers(app)

    api = JsonApi(app)
    api.add_resource(Health, "/health")
    api.add_resource(PatientRegister, "/api/patients/register")
    api.add_resource(PatientLogin, "/api/patients/login")
    api.add_resource(PatientDetail, "/api/patients/<int:patient_id>")
    api.add_resource(PatientVisits, "/api/patients/<int:patient_id>/visits")
    api.add_resource(PatientAppointments, "/api/patients/<int:patient_id>/appointments")
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port= PORT, debug=False)