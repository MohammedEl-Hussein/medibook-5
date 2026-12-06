from app import create_app
from extensions import db
from models import InsurancePlan

PLANS = [
    ("BASIC", "Basic Health", 50.00, 200.00),
    ("GOLD", "Gold Care", 80.00, 500.00),
    ("STAFF", "University Staff", 100.00, 300.00),
]

app = create_app()
with app.app_context():
    for code, name, pct, cap in PLANS:
        if db.session.get(InsurancePlan, code) is None:
            db.session.add(InsurancePlan(plan_code=code, plan_name=name,
                                    coverage_percent=pct, max_coverage=cap))
    db.session.commit()
    print("Seeded insurance plans:", InsurancePlan.query.count())
