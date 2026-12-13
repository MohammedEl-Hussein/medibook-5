class ApiError(Exception):
    """Raise this anywhere in Billing to answer with the project's error format."""
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def error(code, message, status):
    """The project's single error format (ground rule 3)."""
    return {"error": {"code": code, "message": message}}, status
