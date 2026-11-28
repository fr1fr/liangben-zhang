from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.books import router as books_router
from app.api.health import router as health_router
from app.core.config import settings
from app.db import Base, make_engine, make_session_factory
from app.deps import set_session_factory


def create_app(database_url: str | None = None) -> FastAPI:
    url = database_url or settings.database_url
    if url.startswith("sqlite:///"):
        path = url.removeprefix("sqlite:///")
        if path not in ("", ":memory:"):
            Path(path).parent.mkdir(parents=True, exist_ok=True)
    engine = make_engine(url)
    Base.metadata.create_all(engine)
    set_session_factory(make_session_factory(engine))
    app = FastAPI(title=settings.app_name)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(books_router)
    return app


app = create_app()
