from flask import Flask
from flask_restful import Api
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import OperationalError
from flask_cors import CORS

from config import Config
from extensions import db, migrate
import models  # noqa: F401
from errors import ApiError, error
from resources import (HealthResource, PlanResource, QuoteResource,
                       InvoiceListResource, InvoiceResource,
                       InvoiceCancelResource)

# All 5 services share one database: Alembic must only look at OUR tables.
OWNED_TABLES = {"insurance_plans", "invoices"}


def only_my_tables(obj, name, type_, reflected, compare_to):
    if type_ == "table":
        return name in OWNED_TABLES
    table = getattr(obj, "table", None)
    if table is not None:
        return table.name in OWNED_TABLES
    return True


class JsonApi(Api):
    """Every error leaves Billing as JSON in the project's error format."""
    def handle_error(self, e):
        if isinstance(e, ApiError):                    # raised on purpose by our code
            return error(e.code, e.message, e.status)
        if isinstance(e, HTTPException):               # 404, 405 ...
            return error(e.name.upper().replace(" ", "_"), e.description, e.code)
        if isinstance(e, OperationalError):            # MySQL is down
            return error("SERVICE_UNAVAILABLE", "Database is unavailable", 503)
        self.app.logger.exception(e)
        return error("INTERNAL_ERROR", "Unexpected server error", 500)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(
        app, db,
        version_table="alembic_version_billing",
        include_object=only_my_tables,
    )

    api = JsonApi(app)
    api.add_resource(HealthResource, "/health")
    api.add_resource(PlanResource, "/api/billing/plans/<string:plan_code>")
    api.add_resource(QuoteResource, "/api/billing/quote")
    api.add_resource(InvoiceListResource, "/api/billing/invoices")
    api.add_resource(InvoiceResource, "/api/billing/invoices/<int:appointment_id>")
    api.add_resource(InvoiceCancelResource, "/api/billing/invoices/<int:appointment_id>/cancel")

    CORS(app)

    @app.errorhandler(404)
    def not_found(_e):
        return error("NOT_FOUND", "Resource not found", 404)

    @app.errorhandler(405)
    def bad_method(_e):
        return error("METHOD_NOT_ALLOWED", "Method not allowed", 405)

    @app.errorhandler(500)
    def server_error(_e):
        return error("INTERNAL_ERROR", "Unexpected server error", 500)

    return app


if __name__ == "__main__":
    create_app().run(port=5003, debug=True)
