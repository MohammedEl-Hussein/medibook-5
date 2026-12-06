from flask_restful import Resource
from extensions import db
from models import InsurancePlan


def error(code, message, status):
    """The project's single error format (ground rule 3)."""
    return {"error": {"code": code, "message": message}}, status


class HealthResource(Resource):
    def get(self):
        return {"service": "billing", "status": "UP"}, 200


class PlanResource(Resource):
    def get(self, plan_code):
        plan = db.session.get(InsurancePlan, plan_code.strip().upper())
        if plan is None:
            return error("NOT_FOUND", f"Insurance plan '{plan_code}' not found", 404)
        return plan.to_dict(), 200
