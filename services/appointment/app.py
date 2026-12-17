from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from extensions import db, migrate
from errors import JsonApi, register_error_handlers
from resources import BookAppointment, AppointmentDetail, AppointmentList, CancelAppointment, CompleteAppointment, RescheduleAppointment
import models


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(
        app, db,
        version_table="alembic_version_appointment",
        include_object=lambda obj, name, type_, reflected, compare_to:
            not (type_ == "table" and name != "appointments"),
    )

    api = JsonApi(app)
    api.add_resource(BookAppointment,   "/api/appointments/book")
    api.add_resource(AppointmentList,   "/api/appointments")
    api.add_resource(AppointmentDetail, "/api/appointments/<int:appointment_id>")
    api.add_resource(CancelAppointment,   "/api/appointments/<int:appointment_id>/cancel")
    api.add_resource(CompleteAppointment, "/api/appointments/<int:appointment_id>/complete")
    api.add_resource(RescheduleAppointment, "/api/appointments/<int:appointment_id>/reschedule")
    register_error_handlers(app)
    CORS(app)

    @app.get("/health")
    def health():
        return jsonify({"service": "appointment", "status": "UP"})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=5001, debug=True)