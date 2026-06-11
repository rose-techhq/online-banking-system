from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.enums import UserRole
from app.models import User


def fake_hash_password(password: str) -> str:
    return f"hashed_{password}"


def verify_password(raw_password: str, stored_password: str) -> bool:
    return fake_hash_password(raw_password) == stored_password


def get_current_user(user_id: int, db: Session = Depends(get_db)) -> User:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user")
    return user


def require_admin(user_id: int, db: Session = Depends(get_db)) -> User:
    user = get_current_user(user_id, db)
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user


def require_customer(user_id: int, db: Session = Depends(get_db)) -> User:
    user = get_current_user(user_id, db)
    if user.role != UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Customer access required")
    return user
