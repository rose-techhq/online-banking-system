from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import require_customer
from app.database import get_db
from app.models import Account, Notification, TransferRequest, User
from app.schemas import TransferConfirm, TransferInitiate
from app.services import complete_transfer, ensure_active_account

router = APIRouter(prefix="/transfers", tags=["Transfers"])


@router.post("/initiate")
def initiate_transfer(data: TransferInitiate, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    sender = db.query(Account).filter(Account.account_number == data.from_account_number, Account.customer_id == user.id).first()
    receiver = db.query(Account).filter(Account.account_number == data.to_account_number).first()
    if not sender:
        raise HTTPException(status_code=404, detail="Sender account not found")
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver account not found")
    ensure_active_account(sender)
    ensure_active_account(receiver)
    if data.amount > sender.get_balance():
        raise HTTPException(status_code=400, detail="Insufficient balance")

    otp = TransferRequest.generate_otp()
    request = TransferRequest(
        sender_account_id=sender.id,
        receiver_account_id=receiver.id,
        amount=data.amount,
        reference=data.reference,
        otp_code=otp,
        otp_expires_at=TransferRequest.otp_expiry(),
    )
    db.add(request)
    db.add(Notification(user_id=user.id, message=f"Your OTP for transfer RM{data.amount:.2f} is {otp}. It expires in 5 minutes."))
    db.commit()
    db.refresh(request)
    return {"message": "OTP sent successfully", "transfer_request_id": request.id, "demo_otp": otp}


@router.post("/confirm")
def confirm_transfer(data: TransferConfirm, user: User = Depends(require_customer), db: Session = Depends(get_db)):
    request = db.get(TransferRequest, data.transfer_request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Transfer request not found")
    sender = db.get(Account, request.sender_account_id)
    if sender.customer_id != user.id:
        raise HTTPException(status_code=403, detail="Not your transfer request")

    complete_transfer(db, request, data.otp)
    db.commit()
    return {"message": "Transfer completed successfully"}
