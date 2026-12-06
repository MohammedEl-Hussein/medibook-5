from flask_restful import Resource
from sqlalchemy import text
from flask import current_app
from config import SERVICE_NAME
from extensions import db


class HealthResource(Resource):
    def get(self):
        # ping the database so a broken DB connection is visible in the logs but still return 200 status code
        try:
            db.session.execute(text("SELECT 1"))
        except Exception as e:  # never crash the health check
            current_app.logger.warning("Database not reachable: %s", e)
        return {"service": SERVICE_NAME, "status": "UP"}, 200
