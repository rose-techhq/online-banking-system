# Online Banking REST API

A simulated online banking system built with FastAPI.

## Features

### Customer
- Register and login
- Submit account opening application
- Upload identity card path and selfie path
- Accept declaration before submission
- Track application status
- View dashboard and balance
- Manage beneficiaries
- Transfer money with OTP verification
- View transactions
- View notifications

### Admin / Bank Staff
- Review applications
- Approve or reject applications
- Create account after approval
- Freeze or unfreeze accounts
- View customers

### System
- Account activation after own-name incoming transfer
- Third-party funding rejection
- Account number masking
- OTP for every transfer
- Lazy loading using SQLAlchemy relationships
- OOP inheritance/polymorphism/encapsulation examples
- Docker support

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

## Run with Docker

```bash
docker compose up --build
```

## Demo Flow

1. Create admin: `POST /admin/create-admin`
2. Register Alice customer: `POST /auth/register-customer`
3. Register Bob customer: `POST /auth/register-customer`
4. Alice submits application: `POST /customer/applications?user_id=ALICE_ID`
5. Bob submits application: `POST /customer/applications?user_id=BOB_ID`
6. Admin approves both applications: `POST /admin/applications/{id}/approve?user_id=ADMIN_ID`
7. Use exact account numbers from the database or admin response for mock funding.
8. Activate Alice and Bob using `POST /mock-bank/incoming-transfer`
9. Alice initiates transfer: `POST /transfers/initiate?user_id=ALICE_ID`
10. Alice confirms OTP: `POST /transfers/confirm?user_id=ALICE_ID`
