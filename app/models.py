from datetime import datetime, timedelta
from random import randint
from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.enums import AccountStatus, ApplicationStatus, TransactionType, TransferStatus, UserRole


class User(Base):
    """Base user model. Customer and admin share the same table using a role field."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)

    # Lazy loading: related records are only loaded when accessed.
    applications = relationship("AccountApplication", back_populates="customer", lazy="select")
    accounts = relationship("Account", back_populates="customer", lazy="select")
    notifications = relationship("Notification", back_populates="user", lazy="select")

    # Polymorphism: same method, different behavior based on role.
    def get_permissions(self) -> list[str]:
        if self.role == UserRole.ADMIN:
            return ["review_applications", "freeze_accounts", "view_transactions"]
        return ["submit_application", "view_balance", "transfer_money"]


class AccountApplication(Base):
    __tablename__ = "account_applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    ic_number: Mapped[str] = mapped_column(String, nullable=False)
    phone_number: Mapped[str] = mapped_column(String, nullable=False)
    address: Mapped[str] = mapped_column(String, nullable=False)
    occupation: Mapped[str] = mapped_column(String, nullable=False)
    income_range: Mapped[str] = mapped_column(String, nullable=False)
    identity_card_path: Mapped[str] = mapped_column(String, nullable=False)
    selfie_path: Mapped[str] = mapped_column(String, nullable=False)
    terms_accepted: Mapped[bool] = mapped_column(Boolean, default=False)
    privacy_consent: Mapped[bool] = mapped_column(Boolean, default=False)
    own_account_funding_acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[ApplicationStatus] = mapped_column(Enum(ApplicationStatus), default=ApplicationStatus.PENDING_REVIEW)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    customer = relationship("User", back_populates="applications", lazy="select")


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    account_number: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    status: Mapped[AccountStatus] = mapped_column(Enum(AccountStatus), default=AccountStatus.AWAITING_INITIAL_FUNDING)
    _balance: Mapped[float] = mapped_column("balance", Float, default=0.0)

    customer = relationship("User", back_populates="accounts", lazy="select")

    # Encapsulation: balance is changed only through methods.
    def get_balance(self) -> float:
        return self._balance

    def credit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self._balance += amount

    def debit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self._balance:
            raise ValueError("Insufficient balance")
        self._balance -= amount

    def masked_account_number(self) -> str:
        return self.account_number[:-3] + "XXX"


class Beneficiary(Base):
    __tablename__ = "beneficiaries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    beneficiary_name: Mapped[str] = mapped_column(String, nullable=False)
    beneficiary_account_number: Mapped[str] = mapped_column(String, nullable=False)


class TransferRequest(Base):
    __tablename__ = "transfer_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    sender_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)
    receiver_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    reference: Mapped[str] = mapped_column(String, nullable=False)
    otp_code: Mapped[str] = mapped_column(String, nullable=False)
    otp_expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    otp_attempts: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[TransferStatus] = mapped_column(Enum(TransferStatus), default=TransferStatus.PENDING_OTP)

    @staticmethod
    def generate_otp() -> str:
        return str(randint(100000, 999999))

    @staticmethod
    def otp_expiry() -> datetime:
        return datetime.utcnow() + timedelta(minutes=5)


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)
    transaction_type: Mapped[TransactionType] = mapped_column(Enum(TransactionType), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    reference: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    message: Mapped[str] = mapped_column(String, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications", lazy="select")
