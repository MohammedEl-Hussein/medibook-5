from flask import jsonify, current_app
from flask_restful import Api
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import OperationalError, InterfaceError
from extensions import db


STATUS_CODES = {
    400: "VALIDATION_ERROR",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    503: "SERVICE_UNAVAILABLE",
}

def error(code, message, status):
    """Use inside resources:  return error("NOT_FOUND", "...", 404)"""
    return {"error": {"code": code, "message": message}}, status


def handle_any_error(e):
    """Catches unknown URLs, wrong methods and unexpected crashes -> always JSON."""
    if isinstance(e, HTTPException):
        status = e.code
        code = STATUS_CODES.get(status, "HTTP_ERROR")
        message = e.description
    elif isinstance(e, (OperationalError, InterfaceError)):
        # MySQL is stopped / unreachable: tell the caller cleanly (503), never crash
        db.session.rollback()
        current_app.logger.error("Database unavailable: %s", e)
        status, code, message = 503, "SERVICE_UNAVAILABLE", "Database is temporarily unavailable"
    else:
        current_app.logger.exception(e)
        status, code, message = 500, "INTERNAL_ERROR", "Unexpected server error"
    return jsonify({"error": {"code": code, "message": message}}), status


class JsonApi(Api):
    """Flask-RESTful Api that never returns its default {"message": ...} body."""
    def handle_error(self, e):
        return handle_any_error(e)