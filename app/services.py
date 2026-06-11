"""Business service functions for the online banking system."""

from datetime import datetime
from random import randint
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.enums import AccountStatus, ApplicationStatus, TransactionType, TransferStatus
from app.models import Account, AccountApplication, Notification, Transaction, TransferRequest, User

def create_account_number() -> str:
    """Generate a random 9-digit account number."""
    return str(randint(100000000, 999999999))


def create_notification(db: Session, user_id: int, message: str) -> Notification:
    notification = Notification(user_id=user_id, message=message)
    db.add(notification)
    return notification


def approve_application(db: Session, application: AccountApplication) -> Account:
    """Approve an account opening application and create an account."""
    application.status = ApplicationStatus.APPROVED
    account = Account(
        customer_id=application.customer_id,
        account_number=create_account_number(),
        status=AccountStatus.AWAITING_INITIAL_FUNDING,
    )
    db.add(account)
    create_notification(
        db,
        application.customer_id,
        "Your account opening application is approved. Please deposit money via online transfer using your own name. Third-party funding is not allowed.",
    )
    return account


def process_initial_funding(db: Session, account: Account, sender_name: str, amount: float, reference: str) -> None:
    customer_name = account.customer.full_name.strip().lower()
    if sender_name.strip().lower() != customer_name:
        create_notification(
            db,
            account.customer_id,
            "Initial funding rejected. Third-party funding is not allowed. Please transfer using your own name.",
        )
        raise HTTPException(status_code=400, detail="Third-party funding is not allowed")

    account.credit(amount)
    account.status = AccountStatus.ACTIVE
    db.add(Transaction(account_id=account.id, transaction_type=TransactionType.INITIAL_FUNDING, amount=amount, reference=reference))
    create_notification(db, account.customer_id, "Your account has been activated successfully.")


def ensure_active_account(account: Account) -> None:
    if account.status == AccountStatus.FROZEN:
        raise HTTPException(status_code=403, detail="Account is frozen")
    if account.status != AccountStatus.ACTIVE:
        raise HTTPException(status_code=400, detail="Account is not active")


def complete_transfer(db: Session, transfer_request: TransferRequest, otp: str) -> None:
    if transfer_request.status != TransferStatus.PENDING_OTP:
        raise HTTPException(status_code=400, detail="Transfer is not pending OTP")
    if datetime.utcnow() > transfer_request.otp_expires_at:
        transfer_request.status = TransferStatus.FAILED
        raise HTTPException(status_code=400, detail="OTP expired")
    if transfer_request.otp_attempts >= 3:
        transfer_request.status = TransferStatus.FAILED
        raise HTTPException(status_code=400, detail="Too many OTP attempts")
    if transfer_request.otp_code != otp:
        transfer_request.otp_attempts += 1
        raise HTTPException(status_code=400, detail="Invalid OTP")

    sender = db.get(Account, transfer_request.sender_account_id)
    receiver = db.get(Account, transfer_request.receiver_account_id)
    ensure_active_account(sender)
    ensure_active_account(receiver)

    try:
        sender.debit(transfer_request.amount)
        receiver.credit(transfer_request.amount)
    except ValueError as exc:
        transfer_request.status = TransferStatus.FAILED
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    db.add(Transaction(account_id=sender.id, transaction_type=TransactionType.TRANSFER_OUT, amount=transfer_request.amount, reference=transfer_request.reference))
    db.add(Transaction(account_id=receiver.id, transaction_type=TransactionType.TRANSFER_IN, amount=transfer_request.amount, reference=transfer_request.reference))
    transfer_request.status = TransferStatus.COMPLETED
    create_notification(db, sender.customer_id, f"Transfer RM{transfer_request.amount:.2f} successful.")
    create_notification(db, receiver.customer_id, f"You received RM{transfer_request.amount:.2f}.")
