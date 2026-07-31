from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from auth.infrastructure.http import create_auth_router
from auth.infrastructure.persistence.database import create_engine_and_session_factory
from auth.infrastructure.persistence.database_atlas import create_atlas_client_and_db
from config import Settings


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(title="Paqocha API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url],
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    if settings.persistence_type == "atlas":
        _, mongo_db = create_atlas_client_and_db(settings.mongo_url, settings.mongo_db_name)
        app.include_router(create_auth_router(settings, mongo_db=mongo_db))
    else:
        _, session_factory = create_engine_and_session_factory(settings.database_url)
        app.include_router(create_auth_router(settings, session_factory=session_factory))

    @app.get("/")
    def read_root():
        return {"message": "Paqocha API"}

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app(Settings.from_environment())
