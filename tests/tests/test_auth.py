import pytest
from fastapi import HTTPException

from app.auth import (
    fake_hash_password,
    verify_password,
    get_current_user,
    require_admin,
    require_customer,
)
from app.enums import UserRole
from app.models import User


class FakeDb:
    def __init__(self, user=None):
        self.user = user

    def get(self, model, user_id):
        return self.user


def test_fake_hash_password():
    assert fake_hash_password("abc123") == "hashed_abc123"


def test_verify_password_success():
    assert verify_password("abc123", "hashed_abc123") is True


def test_verify_password_fail():
    assert verify_password("wrong", "hashed_abc123") is False


def test_get_current_user_success():
    user = User(id=1, full_name="Admin", email="admin@test.com", role=UserRole.ADMIN)
    db = FakeDb(user=user)

    result = get_current_user(user_id=1, db=db)

    assert result == user


def test_get_current_user_invalid():
    db = FakeDb(user=None)

    with pytest.raises(HTTPException):
        get_current_user(user_id=999, db=db)


def test_require_admin_success():
    user = User(id=1, full_name="Admin", email="admin@test.com", role=UserRole.ADMIN)
    db = FakeDb(user=user)

    result = require_admin(user_id=1, db=db)

    assert result == user


def test_require_admin_forbidden():
    user = User(id=1, full_name="Customer", email="customer@test.com", role=UserRole.CUSTOMER)
    db = FakeDb(user=user)

    with pytest.raises(HTTPException):
        require_admin(user_id=1, db=db)


def test_require_customer_success():
    user = User(id=1, full_name="Customer", email="customer@test.com", role=UserRole.CUSTOMER)
    db = FakeDb(user=user)

    result = require_customer(user_id=1, db=db)

    assert result == user


def test_require_customer_forbidden():
    user = User(id=1, full_name="Admin", email="admin@test.com", role=UserRole.ADMIN)
    db = FakeDb(user=user)

    with pytest.raises(HTTPException):
        require_customer(user_id=1, db=db)