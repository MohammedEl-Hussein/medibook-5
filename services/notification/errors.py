from flask_restful import Api
from werkzeug.exceptions import HTTPException

# HTTP status -> default error code used by the whole team
STATUS_CODES = {
    400: "VALIDATION_ERROR",
    401: "INVALID_CREDENTIALS",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    500: "INTERNAL_ERROR",
    503: "SERVICE_UNAVAILABLE",
}


def error_body(code, message):
    return {"error": {"code": code, "message": message}}


def error_response(status, message, code=None):
    """Return value for a Flask-RESTful method: (body, status)."""
    return error_body(code or STATUS_CODES.get(status, "ERROR"), message), status


class JsonErrorApi(Api):
    """Api that turns every unhandled error into the team's JSON error format."""

    def handle_error(self, e):
        if isinstance(e, HTTPException):
            status = e.code or 500
            message = e.description or e.name
        else:
            status = 500
            message = "Internal server error"
        return self.make_response(error_body(STATUS_CODES.get(status, "ERROR"), message), status)


def register_app_error_handlers(app):
    """Errors raised outside Flask-RESTful resources (e.g. a URL that matches nothing)."""

    @app.errorhandler(HTTPException)
    def _http_error(e):
        status = e.code or 500
        return error_body(STATUS_CODES.get(status, "ERROR"), e.description or e.name), status

    @app.errorhandler(Exception)
    def _any_error(e):
        app.logger.exception(e)
        return error_body("INTERNAL_ERROR", "Internal server error"), 500
