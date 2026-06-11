from enum import Enum


class UserRole(str, Enum):
    CUSTOMER = "CUSTOMER"
    ADMIN = "ADMIN"


class ApplicationStatus(str, Enum):
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class AccountStatus(str, Enum):
    AWAITING_INITIAL_FUNDING = "AWAITING_INITIAL_FUNDING"
    ACTIVE = "ACTIVE"
    FROZEN = "FROZEN"


class TransactionType(str, Enum):
    INITIAL_FUNDING = "INITIAL_FUNDING"
    TRANSFER_IN = "TRANSFER_IN"
    TRANSFER_OUT = "TRANSFER_OUT"


class TransferStatus(str, Enum):
    PENDING_OTP = "PENDING_OTP"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
