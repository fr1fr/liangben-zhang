from app.db import Account, Category, Ledger


def seed_ledger(db, user_id: int) -> Ledger:
    ledger = Ledger(user_id=user_id, name="默认账本")
    db.add(ledger)
    db.flush()
    for name in ("餐饮", "交通", "购物", "其他"):
        db.add(Category(ledger_id=ledger.id, name=name, kind="expense"))
    for name in ("工资", "其他"):
        db.add(Category(ledger_id=ledger.id, name=name, kind="income"))
    for name in ("现金", "微信", "支付宝"):
        db.add(Account(ledger_id=ledger.id, name=name, balance_cents=0))
    return ledger
