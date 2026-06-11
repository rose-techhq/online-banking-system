from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ApplicationCreate(BaseModel):
    ic_number: str
    phone_number: str
    address: str
    occupation: str
    income_range: str
    identity_card_path: str
    selfie_path: str
    terms_accepted: bool
    privacy_consent: bool
    own_account_funding_acknowledged: bool


class IncomingFundingCreate(BaseModel):
    receiver_account_number: str
    sender_name: str
    sender_bank: str
    amount: float
    reference: str


class BeneficiaryCreate(BaseModel):
    beneficiary_name: str
    beneficiary_account_number: str


class TransferInitiate(BaseModel):
    from_account_number: str
    to_account_number: str
    amount: float
    reference: str


class TransferConfirm(BaseModel):
    transfer_request_id: int
    otp: str


class AccountResponse(BaseModel):
    account_number: str
    masked_account_number: str
    status: str
    balance: float
