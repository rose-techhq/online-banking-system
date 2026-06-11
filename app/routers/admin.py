from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import fake_hash_password, require_admin
from app.database import get_db
from app.enums import AccountStatus, ApplicationStatus, UserRole
from app.models import Account, AccountApplication, Notification, User
from app.schemas import UserCreate
from app.services import approve_application

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/create-admin")
def create_admin(data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    admin = User(full_name=data.full_name.upper(), email=data.email, password=fake_hash_password(data.password), role=UserRole.ADMIN)
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return {"message": "Admin created", "user_id": admin.id}


@router.get("/applications")
def list_applications(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(AccountApplication).all()


@router.post("/applications/{application_id}/approve")
def approve(application_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    application = db.get(AccountApplication, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    if application.status != ApplicationStatus.PENDING_REVIEW:
        raise HTTPException(status_code=400, detail="Application is not pending review")
    account = approve_application(db, application)
    db.commit()
    db.refresh(account)
    return {"message": "Application approved", "account_number": account.masked_account_number(), "status": account.status}


@router.post("/applications/{application_id}/reject")
def reject(application_id: int, reason: str, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    application = db.get(AccountApplication, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    application.status = ApplicationStatus.REJECTED
    db.add(Notification(user_id=application.customer_id, message=f"Your application was rejected. Reason: {reason}"))
    db.commit()
    return {"message": "Application rejected"}


@router.get("/customers")
def customers(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(User).filter(User.role == UserRole.CUSTOMER).all()


@router.post("/accounts/{account_id}/freeze")
def freeze_account(account_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    account.status = AccountStatus.FROZEN
    db.add(Notification(user_id=account.customer_id, message="Your account has been frozen due to security review."))
    db.commit()
    return {"message": "Account frozen"}


@router.post("/accounts/{account_id}/unfreeze")
def unfreeze_account(account_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    account.status = AccountStatus.ACTIVE
    db.add(Notification(user_id=account.customer_id, message="Your account has been unfrozen. You may now use online banking services."))
    db.commit()
    return {"message": "Account unfrozen"}
