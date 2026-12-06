from extensions import db


class InsurancePlan(db.Model):
    __tablename__ = "insurance_plans"

    plan_code = db.Column(db.String(20), primary_key=True)
    plan_name = db.Column(db.String(100), nullable=False)
    coverage_percent = db.Column(db.Numeric(5, 2), nullable=False)   # 80.00 = 80%
    max_coverage = db.Column(db.Numeric(10, 2), nullable=False)      # EGP cap per visit

    def to_dict(self):
        # Numeric columns come back as Decimal, which jsonify cannot handle.
        return {
            "plan_code": self.plan_code,
            "plan_name": self.plan_name,
            "coverage_percent": float(self.coverage_percent),
            "max_coverage": float(self.max_coverage),
        }


class Invoice(db.Model):
    """Used from Phase 2 (quote + invoices). Defined now so the first
    migration creates both tables Billing owns."""
    __tablename__ = "invoices"

    invoice_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    appointment_id = db.Column(db.Integer, nullable=False, unique=True)
    patient_id = db.Column(db.Integer, nullable=False)
    consultation_fee = db.Column(db.Numeric(10, 2), nullable=False)
    loyalty_discount = db.Column(db.Numeric(10, 2), nullable=False)
    insurance_covered = db.Column(db.Numeric(10, 2), nullable=False)
    booking_fee = db.Column(db.Numeric(10, 2), nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(
        db.Enum("ISSUED", "CANCELLED", name="invoice_status"),
        nullable=False, default="ISSUED", server_default="ISSUED",
    )
    created_at = db.Column(db.DateTime, server_default=db.func.now())
