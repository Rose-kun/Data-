from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum


class TransactionStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(frozen=True, slots=True)
class Transaction:
    id: int
    account_from: int
    account_to: int
    amount: Decimal
    timestamp: int
    status: TransactionStatus = TransactionStatus.PENDING
    priority: int = 0

    def __post_init__(self):
        for name in ("id", "account_from", "account_to", "timestamp", "priority"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")
        if self.id < 0 or self.account_from < 0 or self.account_to < 0 or self.timestamp < 0:
            raise ValueError("IDs, accounts and timestamp must be non-negative")
        if self.account_from == self.account_to:
            raise ValueError("source and destination accounts must differ")
        if not 0 <= self.priority <= 9:
            raise ValueError("priority must be between 0 and 9")
        try:
            amount = self.amount if isinstance(self.amount, Decimal) else Decimal(str(self.amount))
        except (InvalidOperation, ValueError) as exc:
            raise TypeError("amount must be decimal-compatible") from exc
        if not amount.is_finite() or amount <= 0:
            raise ValueError("amount must be finite and positive")
        object.__setattr__(self, "amount", amount)
        if not isinstance(self.status, TransactionStatus):
            try:
                object.__setattr__(self, "status", TransactionStatus(self.status))
            except (ValueError, TypeError) as exc:
                raise ValueError("invalid transaction status") from exc
