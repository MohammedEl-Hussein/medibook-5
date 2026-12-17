# Billing Service (MediBook-5) - port 5003

Owns the tables `insurance_plans` and `invoices`. Calls Doctor (5002) for the fee
and Patient (5004) for the insurance plan and completed visits.
Team parameters (T = 5): booking fee 25 EGP, loyalty threshold 5 visits, discount 10%.

## Run
1. `python -m venv venv` then activate it, then `pip install -r requirements.txt`
2. In MySQL create `clinic_system` and `clinic_user` (see the team README).
3. `flask --app app db upgrade`   (creates the tables from `migrations/`)
4. `python seed.py`               (adds BASIC, GOLD, STAFF)
5. `python app.py`                (http://127.0.0.1:5003)

## Endpoints
| Method | Path | Result | Errors |
|---|---|---|---|
| GET | /health | `{"service":"billing","status":"UP"}` | |
| GET | /api/billing/plans/{plan_code} | one plan | 404 |
| POST | /api/billing/quote | price breakdown, saves nothing | 400, 404, 503 |
| POST | /api/billing/invoices | calculate and save, 201 | 400, 404, 409 INVOICE_EXISTS, 503 |
| GET | /api/billing/invoices/{appointment_id} | the invoice | 404 |
| PUT | /api/billing/invoices/{appointment_id}/cancel | status becomes CANCELLED | 404, 409 INVALID_STATUS |

## Price rules (pricing.py)
loyalty = 10% of fee if completed_visits >= 5; insurance covers its % of (fee - loyalty)
up to the plan cap; total = fee - loyalty - insurance + 25.

## Files
`pricing.py` the maths only - `clients.py` calls to Doctor/Patient with timeout 3 -
`resources.py` endpoints - `models.py` tables - `config.py` T values and URLs -
`test_pricing.py` run with `python test_pricing.py`.
