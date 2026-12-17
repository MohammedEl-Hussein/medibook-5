from flask import jsonify, make_response
from flask_restful import Api
from sqlalchemy.exc import InterfaceError, OperationalError
from werkzeug.exceptions import HTTPException

class ApiError(Exception):
    def __init__(self, status, code, message):
        self.status, self.code, self.message = status, code, message

def err(status, code, message):
    return make_response(jsonify({"error": {"code": code, "message": message}}), status)

class JsonApi(Api):
    def handle_error(self, e):
        if isinstance(e, ApiError):
            return err(e.status, e.code, e.message)
        if isinstance(e, HTTPException):
            code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(e.code, "ERROR")
            return err(e.code, code, e.description)
        if isinstance(e, (OperationalError, InterfaceError)):
            return err(503, "SERVICE_UNAVAILABLE", "Database is temporarily unavailable")
        return err(500, "INTERNAL_ERROR", "Unexpected error")



def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(e):
        return err(e.status, e.code, e.message)

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        code = {400: "VALIDATION_ERROR", 404: "NOT_FOUND",
                405: "METHOD_NOT_ALLOWED"}.get(e.code, "ERROR")
        return err(e.code, code, e.description)

    @app.errorhandler(OperationalError)
    @app.errorhandler(InterfaceError)
    def handle_db_down(e):
        return err(503, "SERVICE_UNAVAILABLE", "Database is temporarily unavailable")

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        app.logger.exception(e)
        return err(500, "INTERNAL_ERROR", "Unexpected error")