from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import User
from app.deps import current_user, get_db
from app.schemas import LoginIn, RegisterIn, TokenOut
from app.security import create_token, hash_password, verify_password
from app.seed import seed_ledger

router = APIRouter()


@router.post("/register", response_model=TokenOut)
def register(body: RegisterIn, db: Session = Depends(get_db)) -> TokenOut:
    email = body.email.strip().lower()
    exists = db.scalar(select(User).where(User.email == email))
    if exists is not None:
        raise HTTPException(status_code=400, detail="这个邮箱已经注册")
    user = User(email=email, password_hash=hash_password(body.password))
    db.add(user)
    db.flush()
    seed_ledger(db, user.id)
    db.commit()
    return TokenOut(access_token=create_token(user.id))


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)) -> TokenOut:
    email = body.email.strip().lower()
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(user.password_hash, body.password):
        raise HTTPException(status_code=401, detail="邮箱或密码错误")
    return TokenOut(access_token=create_token(user.id))


@router.get("/me")
def me(user: User = Depends(current_user)) -> dict[str, str]:
    return {"email": user.email}
