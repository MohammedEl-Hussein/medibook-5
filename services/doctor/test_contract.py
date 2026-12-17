"""
Contract test for the Doctor & Schedule service (port 5002).
Checks every call that Appointment, Billing, Notification and the JSP app make.
Run:  python test_contract.py          (service must be running)
Uses only the Python standard library, so nothing extra to install.
"""
import json
import sys
import threading
import time
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:5002"
results = []


def call(method, path):
    """Returns (status, parsed_json_or_None, raw_text, seconds)."""
    req = urllib.request.Request(BASE + path, method=method)
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            raw = resp.read().decode()
            status = resp.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        status = e.code
    took = time.time() - start
    try:
        body = json.loads(raw)
    except ValueError:
        body = None
    return status, body, raw, took


def check(name, ok, detail=""):
    results.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "   -> " + detail))


def is_error(body, code):
    return isinstance(body, dict) and body.get("error", {}).get("code") == code \
        and "message" in body["error"]


# ------------------------------------------------------------ health
s, b, raw, t = call("GET", "/health")
check("GET /health", s == 200 and b == {"service": "doctor", "status": "UP"}, raw)

# ------------------------------------------------------------ doctors
s, b, raw, t = call("GET", "/api/doctors")
check("GET /api/doctors returns 5 doctors", s == 200 and isinstance(b, list) and len(b) == 5, raw)
check("Doctor JSON has the 5 required keys",
      s == 200 and set(b[0].keys()) == {"doctor_id", "name", "specialty", "consultation_fee", "room"}, raw)

s, b, raw, t = call("GET", "/api/doctors?specialty=ENT")
check("GET /api/doctors?specialty=ENT -> only ENT", s == 200 and len(b) == 1 and b[0]["specialty"] == "ENT", raw)

s, b, raw, t = call("GET", "/api/doctors?specialty=xyz")
check("GET /api/doctors?specialty=xyz -> []", s == 200 and b == [], raw)

s, b, raw, t = call("GET", "/api/doctors/1")
check("GET /api/doctors/1 fee is a number (Billing needs it)",
      s == 200 and isinstance(b["consultation_fee"], (int, float)) and b["consultation_fee"] == 600.0, raw)
check("GET /api/doctors/1 has name + room (Notification needs them)",
      s == 200 and b["name"] == "Dr. Mona Khaled" and b["room"] == "A-101", raw)

s, b, raw, t = call("GET", "/api/doctors/99")
check("GET /api/doctors/99 -> 404 NOT_FOUND", s == 404 and is_error(b, "NOT_FOUND"), raw)

# ------------------------------------------------------------ slots list
s, b, raw, t = call("GET", "/api/doctors/1/slots")
ok = s == 200 and isinstance(b, list) and all(x["status"] == "AVAILABLE" for x in b)
ok = ok and b == sorted(b, key=lambda x: (x["slot_date"], x["start_time"]))
check("GET /api/doctors/1/slots -> only AVAILABLE, sorted", ok, raw)

s, b, raw, t = call("GET", "/api/doctors/1/slots?date=2026-12-27")
check("GET slots?date=2026-12-27 -> only that date",
      s == 200 and all(x["slot_date"] == "2026-12-27" for x in b), raw)

s, b, raw, t = call("GET", "/api/doctors/1/slots?date=27-12-2026")
check("GET slots?date=27-12-2026 -> 400 VALIDATION_ERROR", s == 400 and is_error(b, "VALIDATION_ERROR"), raw)

s, b, raw, t = call("GET", "/api/doctors/99/slots")
check("GET /api/doctors/99/slots -> 404", s == 404 and is_error(b, "NOT_FOUND"), raw)

# ------------------------------------------------------------ status filter (used by the F1 dashboard)
s, b, raw, t = call("GET", "/api/doctors/1/slots?status=ALL")
check("GET slots?status=ALL -> all 4 slots of doctor 1", s == 200 and len(b) == 4, raw)

s, b, raw, t = call("GET", "/api/doctors/1/slots?status=BOOKED")
check("GET slots?status=BOOKED -> only BOOKED slots",
      s == 200 and all(x["status"] == "BOOKED" for x in b), raw)

s, b, raw, t = call("GET", "/api/doctors/1/slots?status=oops")
check("GET slots?status=oops -> 400 VALIDATION_ERROR", s == 400 and is_error(b, "VALIDATION_ERROR"), raw)

# ------------------------------------------------------------ one slot
s, b, raw, t = call("GET", "/api/slots/1")
check("GET /api/slots/1 has HH:MM time and YYYY-MM-DD date",
      s == 200 and len(b["start_time"]) == 5 and len(b["slot_date"]) == 10, raw)
check("GET /api/slots/1 has doctor_id (Appointment compares it)", s == 200 and b["doctor_id"] == 1, raw)

s, b, raw, t = call("GET", "/api/slots/9999")
check("GET /api/slots/9999 -> 404", s == 404 and is_error(b, "NOT_FOUND"), raw)

# ------------------------------------------------------------ reserve / release
s, b, raw, t = call("GET", "/api/doctors/5/slots")
if s != 200 or not b:
    print("SKIP  reserve/release tests: doctor 5 has no AVAILABLE slot (release one in MySQL first)")
    test_slot = None
else:
    test_slot = b[0]["slot_id"]

if test_slot:
    s, b, raw, t = call("PUT", f"/api/slots/{test_slot}/reserve")
    check(f"PUT reserve slot {test_slot} -> 200 BOOKED", s == 200 and b["status"] == "BOOKED", raw)

    s, b, raw, t = call("PUT", f"/api/slots/{test_slot}/reserve")
    check("PUT reserve again -> 409 SLOT_NOT_AVAILABLE", s == 409 and is_error(b, "SLOT_NOT_AVAILABLE"), raw)

    s, b, raw, t = call("GET", "/api/doctors/5/slots")
    check("Booked slot disappears from the available list",
          s == 200 and all(x["slot_id"] != test_slot for x in b), raw)

    s, b, raw, t = call("PUT", f"/api/slots/{test_slot}/release")
    check("PUT release -> 200 AVAILABLE", s == 200 and b["status"] == "AVAILABLE", raw)

    s, b, raw, t = call("PUT", f"/api/slots/{test_slot}/release")
    check("PUT release again -> 409 INVALID_STATUS", s == 409 and is_error(b, "INVALID_STATUS"), raw)

s, b, raw, t = call("PUT", "/api/slots/9999/reserve")
check("PUT reserve 9999 -> 404", s == 404 and is_error(b, "NOT_FOUND"), raw)
s, b, raw, t = call("PUT", "/api/slots/9999/release")
check("PUT release 9999 -> 404", s == 404 and is_error(b, "NOT_FOUND"), raw)

# ------------------------------------------------------------ race condition
if test_slot:
    codes = []

    def worker():
        codes.append(call("PUT", f"/api/slots/{test_slot}/reserve")[0])

    threads = [threading.Thread(target=worker) for _ in range(10)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    check("10 simultaneous reserves -> exactly ONE 200, nine 409",
          codes.count(200) == 1 and codes.count(409) == 9, str(sorted(codes)))
    call("PUT", f"/api/slots/{test_slot}/release")   # clean up

# ------------------------------------------------------------ error format
s, b, raw, t = call("GET", "/api/nothing")
check("Unknown URL -> JSON 404 (never HTML)", s == 404 and is_error(b, "NOT_FOUND"), raw[:80])
s, b, raw, t = call("POST", "/api/doctors")
check("POST /api/doctors -> JSON 405", s == 405 and is_error(b, "METHOD_NOT_ALLOWED"), raw[:80])

# ------------------------------------------------------------ speed (timeout=3 in other services)
s, b, raw, t = call("GET", "/api/doctors/1")
check(f"Response time {t:.2f}s is well under the 3s timeout", t < 1.0, f"{t:.2f}s")

print()
print(f"{sum(results)} / {len(results)} checks passed")
sys.exit(0 if all(results) else 1)