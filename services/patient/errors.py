from flask import current_app, jsonify
from flask_restful import Api
from sqlalchemy.exc import OperationalError
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def error_response(status, code, message):
    response = jsonify({"error": {"code": code, "message": message}})
    response.status_code = status
    return response


_HTTP_CODES = {
    400: "VALIDATION_ERROR",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    415: "VALIDATION_ERROR",
}


def handle_exception(e):
    if isinstance(e, ApiError):
        return error_response(e.status, e.code, e.message)

    if isinstance(e, HTTPException):
        status = e.code or 500
        code = _HTTP_CODES.get(status, "INTERNAL_ERROR" if status >= 500 else "ERROR")
        message = "Resource not found" if status == 404 else (e.description or code)
        return error_response(status, code, message)

    if isinstance(e, OperationalError):
        current_app.logger.error("Database unavailable: %s", e)
        return error_response(503, "SERVICE_UNAVAILABLE", "Database is unavailable")

    current_app.logger.exception("Unhandled error")
    return error_response(500, "INTERNAL_ERROR", "Unexpected server error")


class JsonApi(Api):
    def handle_error(self, e):
        return handle_exception(e)


def register_error_handlers(app):
    # Covers URLs that do not belong to any Flask-RESTful resource.
    app.register_error_handler(Exception, handle_exception)