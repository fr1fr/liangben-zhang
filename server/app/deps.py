from collections.abc import Generator

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db import User
from app.security import read_user_id

_bearer = HTTPBearer(auto_error=False)
_session_factory = None


def set_session_factory(factory) -> None:
    global _session_factory
    _session_factory = factory


def get_db() -> Generator[Session, None, None]:
    db = _session_factory()
    try:
        yield db
    finally:
        db.close()


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=401, detail="未登录")
    user_id = read_user_id(credentials.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="登录已失效")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="登录已失效")
    return user
