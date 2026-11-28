from datetime import datetime

from pydantic import BaseModel, Field


class RegisterIn(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LedgerOut(BaseModel):
    id: int
    name: str


class CategoryOut(BaseModel):
    id: int
    name: str
    kind: str


class AccountOut(BaseModel):
    id: int
    name: str
    balance_cents: int


class TransactionIn(BaseModel):
    ledger_id: int
    type: str
    amount_cents: int = Field(gt=0)
    account_id: int
    to_account_id: int | None = None
    category_id: int | None = None
    note: str = ""
    occurred_at: datetime | None = None


class TransactionOut(BaseModel):
    id: int
    type: str
    amount_cents: int
    account_id: int
    to_account_id: int | None
    category_id: int | None
    category_name: str | None
    note: str
    occurred_at: datetime


class SummaryOut(BaseModel):
    expense_cents: int
    income_cents: int
    balance_cents: int
