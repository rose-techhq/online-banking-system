from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Account
from app.schemas import IncomingFundingCreate
from app.services import process_initial_funding

router = APIRouter(prefix="/mock-bank", tags=["Mock Bank"])


@router.post("/incoming-transfer")
def incoming_transfer(data: IncomingFundingCreate, db: Session = Depends(get_db)):
    account = db.query(Account).filter(Account.account_number == data.receiver_account_number).first()
    if not account:
        raise HTTPException(status_code=404, detail="Receiver account not found")
    process_initial_funding(db, account, data.sender_name, data.amount, data.reference)
    db.commit()
    return {"message": "Incoming transfer accepted and account activated"}
