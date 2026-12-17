from datetime import datetime
from flask import request
from flask_restful import Resource
from sqlalchemy import update, func

from extensions import db
from models import Doctor, Slot
from errors import error
from config import SERVICE_NAME


class HealthResource(Resource):
    def get(self):
        return {"service": SERVICE_NAME, "status": "UP"}, 200


class DoctorListResource(Resource):
    # GET /api/doctors?specialty=ENT
    def get(self):
        specialty = request.args.get("specialty")
        query = Doctor.query
        if specialty:
            query = query.filter(func.lower(Doctor.specialty) == specialty.strip().lower())
        doctors = query.order_by(Doctor.doctor_id).all()
        return [d.to_dict() for d in doctors], 200


class DoctorResource(Resource):
    # GET /api/doctors/<id>
    def get(self, doctor_id):
        doctor = db.session.get(Doctor, doctor_id)
        if doctor is None:
            return error("NOT_FOUND", f"Doctor {doctor_id} not found", 404)
        return doctor.to_dict(), 200


class DoctorSlotsResource(Resource):
    # GET /api/doctors/<id>/slots?date=2026-12-27
    def get(self, doctor_id):
        doctor = db.session.get(Doctor, doctor_id)
        if doctor is None:
            return error("NOT_FOUND", f"Doctor {doctor_id} not found", 404)

        
        # default is AVAILABLE (what the spec says); BOOKED is used by the doctor dashboard (F1)
        status = request.args.get("status", "AVAILABLE").strip().upper()
        if status not in ("AVAILABLE", "BOOKED", "ALL"):
            return error("VALIDATION_ERROR", "status must be AVAILABLE, BOOKED or ALL", 400)

        query = Slot.query.filter_by(doctor_id=doctor_id)
        if status != "ALL":
            query = query.filter_by(status=status)

            
        date_str = request.args.get("date")
        if date_str:
            try:
                day = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                return error("VALIDATION_ERROR", "date must be in YYYY-MM-DD format", 400)
            query = query.filter(Slot.slot_date == day)

        slots = query.order_by(Slot.slot_date, Slot.start_time).all()
        return [s.to_dict() for s in slots], 200


class SlotResource(Resource):
    # GET /api/slots/<id>
    def get(self, slot_id):
        slot = db.session.get(Slot, slot_id)
        if slot is None:
            return error("NOT_FOUND", f"Slot {slot_id} not found", 404)
        return slot.to_dict(), 200


class SlotReserveResource(Resource):
    # PUT /api/slots/<id>/reserve   (atomic: one UPDATE, then check rowcount)
    def put(self, slot_id):
        result = db.session.execute(
            update(Slot)
            .where(Slot.slot_id == slot_id, Slot.status == "AVAILABLE")
            .values(status="BOOKED")
        )
        db.session.commit()

        if result.rowcount == 0:
            slot = db.session.get(Slot, slot_id)
            if slot is None:
                return error("NOT_FOUND", f"Slot {slot_id} not found", 404)
            return error("SLOT_NOT_AVAILABLE", f"Slot {slot_id} is already booked", 409)

        return db.session.get(Slot, slot_id).to_dict(), 200


class SlotReleaseResource(Resource):
    # PUT /api/slots/<id>/release
    def put(self, slot_id):
        result = db.session.execute(
            update(Slot)
            .where(Slot.slot_id == slot_id, Slot.status == "BOOKED")
            .values(status="AVAILABLE")
        )
        db.session.commit()

        if result.rowcount == 0:
            slot = db.session.get(Slot, slot_id)
            if slot is None:
                return error("NOT_FOUND", f"Slot {slot_id} not found", 404)
            return error("INVALID_STATUS", f"Slot {slot_id} is not booked", 409)

        return db.session.get(Slot, slot_id).to_dict(), 200