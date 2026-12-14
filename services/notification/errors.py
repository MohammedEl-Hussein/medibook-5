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

class ApiError(Exception):
    """Raise this anywhere to stop the request with a JSON error.

    Example: raise ApiError(404, "NOT_FOUND", "Appointment 15 not found")
    """

    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
def error_body(code, message):
    return {"error": {"code": code, "message": message}}


def to_error(e):
    """Any exception -> (body, status) in the team's error format."""
    if isinstance(e, ApiError):
        return error_body(e.code, e.message), e.status
    if isinstance(e, HTTPException):
        status = e.code or 500
        return error_body(STATUS_CODES.get(status, "ERROR"), e.description or e.name), status
    return error_body("INTERNAL_ERROR", "Internal server error"), 500


class JsonErrorApi(Api):
    """Errors raised inside our resources leave as JSON, never as HTML."""

    def handle_error(self, e):
        body, status = to_error(e)
        return self.make_response(body, status)


def register_app_error_handlers(app):
    """Errors raised outside Flask-RESTful resources (e.g. a URL that matches nothing)."""

    @app.errorhandler(Exception)
    def _any_error(e):
        if not isinstance(e, (ApiError, HTTPException)):
            app.logger.exception(e)
        return to_error(e)
