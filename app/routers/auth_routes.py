from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import fake_hash_password, verify_password
from app.database import get_db
from app.enums import UserRole
from app.models import User
from app.schemas import LoginRequest, UserCreate

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register-customer")
def register_customer(data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        full_name=data.full_name.upper(),
        email=data.email,
        password=fake_hash_password(data.password),
        role=UserRole.CUSTOMER,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "Customer registered", "user_id": user.id, "permissions": user.get_permissions()}


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"message": "Login successful", "user_id": user.id, "role": user.role, "permissions": user.get_permissions()}
