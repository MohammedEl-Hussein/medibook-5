from datetime import date, time
from app import create_app
from extensions import db
from models import Doctor, Slot

DOCTORS = [
    ("Dr. Mona Khaled", "Cardiology",  600.00, "A-101"),
    ("Dr. Hany Fawzy",  "ENT",         350.00, "A-102"),
    ("Dr. Salma Adel",  "Dermatology", 400.00, "B-201"),
    ("Dr. Omar Nabil",  "Pediatrics",  300.00, "B-202"),
    ("Dr. Laila Samir", "Dentistry",   250.00, "C-301"),
]

SLOT_TIMES = [
    (date(2026, 12, 27), time(10, 0)),
    (date(2026, 12, 27), time(10, 30)),
    (date(2026, 12, 28), time(11, 0)),
    (date(2026, 12, 28), time(11, 30)),
]

app = create_app()

with app.app_context():
    if Doctor.query.count() > 0:
        print("Already seeded - nothing to do.")
    else:
        doctors = [Doctor(name=n, specialty=s, consultation_fee=f, room=r)
                   for n, s, f, r in DOCTORS]
        db.session.add_all(doctors)
        db.session.flush()                      # gives each doctor its doctor_id

        for d in doctors:
            for slot_date, start in SLOT_TIMES:
                db.session.add(Slot(doctor_id=d.doctor_id,
                                    slot_date=slot_date, start_time=start))
        db.session.commit()
        print("Seeded 5 doctors and 20 slots.")