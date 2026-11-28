from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Account, Category, Ledger, Transaction, User
from app.deps import current_user, get_db
from app.schemas import (
    AccountOut,
    CategoryOut,
    LedgerOut,
    SummaryOut,
    TransactionIn,
    TransactionOut,
)

router = APIRouter()


def _ledger(db: Session, user: User, ledger_id: int) -> Ledger:
    ledger = db.get(Ledger, ledger_id)
    if ledger is None or ledger.user_id != user.id:
        raise HTTPException(status_code=404, detail="账本不存在")
    return ledger


def _account(db: Session, ledger_id: int, account_id: int) -> Account:
    account = db.get(Account, account_id)
    if account is None or account.ledger_id != ledger_id:
        raise HTTPException(status_code=400, detail="账户不存在")
    return account


@router.get("/ledgers", response_model=list[LedgerOut])
def ledgers(user: User = Depends(current_user), db: Session = Depends(get_db)) -> list[Ledger]:
    return list(db.scalars(select(Ledger).where(Ledger.user_id == user.id)))


@router.get("/categories", response_model=list[CategoryOut])
def categories(
    ledger_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> list[Category]:
    _ledger(db, user, ledger_id)
    return list(db.scalars(select(Category).where(Category.ledger_id == ledger_id)))


@router.get("/accounts", response_model=list[AccountOut])
def accounts(
    ledger_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> list[Account]:
    _ledger(db, user, ledger_id)
    return list(db.scalars(select(Account).where(Account.ledger_id == ledger_id)))


@router.post("/transactions", response_model=TransactionOut)
def create_transaction(
    body: TransactionIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> TransactionOut:
    _ledger(db, user, body.ledger_id)
    if body.type not in ("expense", "income", "transfer"):
        raise HTTPException(status_code=400, detail="类型不对")
    account = _account(db, body.ledger_id, body.account_id)
    category = None
    to_account = None
    if body.type == "transfer":
        if body.to_account_id is None or body.to_account_id == body.account_id:
            raise HTTPException(status_code=400, detail="转账要选两个不同账户")
        to_account = _account(db, body.ledger_id, body.to_account_id)
        account.balance_cents -= body.amount_cents
        to_account.balance_cents += body.amount_cents
    else:
        if body.category_id is None:
            raise HTTPException(status_code=400, detail="请选择分类")
        category = db.get(Category, body.category_id)
        if category is None or category.ledger_id != body.ledger_id or category.kind != body.type:
            raise HTTPException(status_code=400, detail="分类不存在")
        if body.type == "expense":
            account.balance_cents -= body.amount_cents
        else:
            account.balance_cents += body.amount_cents
    occurred = body.occurred_at or datetime.now(timezone.utc)
    row = Transaction(
        ledger_id=body.ledger_id,
        type=body.type,
        amount_cents=body.amount_cents,
        account_id=account.id,
        to_account_id=None if to_account is None else to_account.id,
        category_id=None if category is None else category.id,
        note=body.note.strip(),
        occurred_at=occurred.replace(tzinfo=None),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _out(row, category.name if category else None)


@router.get("/transactions", response_model=list[TransactionOut])
def list_transactions(
    ledger_id: int,
    month: str,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> list[TransactionOut]:
    _ledger(db, user, ledger_id)
    start, end = _month_range(month)
    rows = db.scalars(
        select(Transaction)
        .where(
            Transaction.ledger_id == ledger_id,
            Transaction.occurred_at >= start,
            Transaction.occurred_at < end,
        )
        .order_by(Transaction.occurred_at.desc(), Transaction.id.desc())
    )
    result = []
    for row in rows:
        name = None if row.category_id is None else db.get(Category, row.category_id).name
        result.append(_out(row, name))
    return result


@router.get("/summary", response_model=SummaryOut)
def summary(
    ledger_id: int,
    month: str,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> SummaryOut:
    _ledger(db, user, ledger_id)
    start, end = _month_range(month)
    rows = db.scalars(
        select(Transaction).where(
            Transaction.ledger_id == ledger_id,
            Transaction.occurred_at >= start,
            Transaction.occurred_at < end,
        )
    )
    expense = 0
    income = 0
    for row in rows:
        if row.type == "expense":
            expense += row.amount_cents
        elif row.type == "income":
            income += row.amount_cents
    return SummaryOut(expense_cents=expense, income_cents=income, balance_cents=income - expense)


def _month_range(month: str) -> tuple[datetime, datetime]:
    try:
        year_text, month_text = month.split("-")
        year = int(year_text)
        month_number = int(month_text)
        start = datetime(year, month_number, 1)
    except ValueError as error:
        raise HTTPException(status_code=400, detail="月份格式应为 YYYY-MM") from error
    if month_number == 12:
        end = datetime(year + 1, 1, 1)
    else:
        end = datetime(year, month_number + 1, 1)
    return start, end


def _out(row: Transaction, category_name: str | None) -> TransactionOut:
    return TransactionOut(
        id=row.id,
        type=row.type,
        amount_cents=row.amount_cents,
        account_id=row.account_id,
        to_account_id=row.to_account_id,
        category_id=row.category_id,
        category_name=category_name,
        note=row.note,
        occurred_at=row.occurred_at,
    )
