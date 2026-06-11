from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import require_customer
from app.database import get_db
from app.enums import AccountStatus, ApplicationStatus
from app.models import Account, AccountApplication, Beneficiary, Notification, Transaction, User
from app.schemas import ApplicationCreate, BeneficiaryCreate

router = APIRouter(prefix="/customer", tags=["Customer"])


@router.post("/applications")
def submit_application(data: ApplicationCreate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    if not (data.terms_accepted and data.privacy_consent and data.own_account_funding_acknowledged):
        raise HTTPException(status_code=400, detail="All declarations must be accepted before submission")

    application = AccountApplication(customer_id=user.id, **data.model_dump())
    db.add(application)
    db.add(Notification(user_id=user.id, message="Your account opening application has been submitted successfully."))
    db.commit()
    db.refresh(application)
    return {"message": "Application submitted", "application_id": application.id, "status": application.status}


@router.get("/applications/status")
def application_status(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    application = db.query(AccountApplication).filter(AccountApplication.customer_id == user.id).order_by(AccountApplication.id.desc()).first()
    if not application:
        raise HTTPException(status_code=404, detail="No application found")
    return {"application_id": application.id, "status": application.status}


@router.get("/dashboard")
def dashboard(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    accounts = db.query(Account).filter(Account.customer_id == user.id).all()
    return {
        "customer_name": user.full_name,
        "accounts": [
            {
                "account_number": account.masked_account_number(),
                "status": account.status,
                "balance": account.get_balance(),
            }
            for account in accounts
        ],
    }


@router.post("/beneficiaries")
def add_beneficiary(data: BeneficiaryCreate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    beneficiary = Beneficiary(customer_id=user.id, **data.model_dump())
    db.add(beneficiary)
    db.commit()
    db.refresh(beneficiary)
    return {"message": "Beneficiary added", "beneficiary_id": beneficiary.id}


@router.get("/beneficiaries")
def list_beneficiaries(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    beneficiaries = db.query(Beneficiary).filter(Beneficiary.customer_id == user.id).all()
    return [
        {
            "name": b.beneficiary_name,
            "account_number": b.beneficiary_account_number[:-3] + "XXX",
        }
        for b in beneficiaries
    ]


@router.get("/transactions")
def transactions(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    account_ids = [a.id for a in db.query(Account).filter(Account.customer_id == user.id).all()]
    records = db.query(Transaction).filter(Transaction.account_id.in_(account_ids)).all()
    return records


@router.get("/notifications")
def notifications(user: User = Depends(require_customer), db: Session = Depends(get_db)):
    return db.query(Notification).filter(Notification.user_id == user.id).order_by(Notification.created_at.desc()).all()
