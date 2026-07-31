from collections.abc import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from auth.application.dtos import SignInWithOAuthInput, UserOutput
from auth.application.exceptions import AuthApplicationError, UnauthorizedUserListError
from auth.application.ports import UserRepository
from auth.application.use_cases import ListUsersUseCase, SignInWithOAuthUseCase
from auth.domain.entities.user import User
from auth.infrastructure.oauth.google_sso import GoogleSSOClient
from auth.infrastructure.persistence.repository import SQLAlchemyUserRepository
from auth.infrastructure.persistence.repository_atlas import MongoAtlasUserRepository
from auth.infrastructure.security.jwt_tokens import (
    InvalidAccessTokenError,
    PyJWTAccessTokenIssuer,
    PyJWTAccessTokenVerifier,
)
from config import Settings


SESSION_COOKIE = "paqocha_session"


def create_auth_router(
    settings: Settings,
    session_factory: async_sessionmaker[AsyncSession] | None = None,
    mongo_db: AsyncIOMotorDatabase | None = None,
) -> APIRouter:
    router = APIRouter(tags=["auth"])
    google_sso = GoogleSSOClient(
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        redirect_uri=settings.google_redirect_uri,
        cookie_secure=settings.cookie_secure,
    )
    token_issuer = PyJWTAccessTokenIssuer(
        secret_key=settings.jwt_secret_key,
        expiration_minutes=settings.jwt_expiration_minutes,
    )
    token_verifier = PyJWTAccessTokenVerifier(secret_key=settings.jwt_secret_key)

    async def get_repository() -> AsyncGenerator[UserRepository, None]:
        if settings.persistence_type == "atlas":
            if mongo_db is None:
                raise RuntimeError("MongoDB database is not configured.")
            yield MongoAtlasUserRepository(mongo_db)
        else:
            if session_factory is None:
                raise RuntimeError("SQL session factory is not configured.")
            async with session_factory() as session:
                try:
                    yield SQLAlchemyUserRepository(session)
                    await session.commit()
                except Exception:
                    await session.rollback()
                    raise

    async def get_current_user(
        request: Request, repository: UserRepository = Depends(get_repository)
    ) -> User:
        token = request.cookies.get(SESSION_COOKIE)
        if token is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
        try:
            user_id = token_verifier.subject(token)
        except InvalidAccessTokenError as error:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error)) from error
        user = await repository.get_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session user no longer exists.")
        return user

    @router.get("/auth/google/login")
    async def google_login() -> RedirectResponse:
        return await google_sso.login_redirect()

    @router.get("/auth/google/callback")
    async def google_callback(
        request: Request, repository: UserRepository = Depends(get_repository)
    ) -> RedirectResponse:
        try:
            identity = await google_sso.verified_identity(request)
        except ValueError as error:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error)) from error
        try:
            result = await SignInWithOAuthUseCase(
                repository=repository,
                token_issuer=token_issuer,
                superadmin_email=settings.superadmin_email,
            ).execute(SignInWithOAuthInput(identity=identity))
        except AuthApplicationError as error:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

        response = RedirectResponse(f"{settings.frontend_url}/dashboard", status_code=status.HTTP_303_SEE_OTHER)
        response.set_cookie(
            key=SESSION_COOKIE,
            value=result.access_token,
            max_age=settings.jwt_expiration_minutes * 60,
            httponly=True,
            secure=settings.cookie_secure,
            samesite="lax",
            path="/",
            domain=settings.cookie_domain,
        )
        response.delete_cookie("sso_state", path="/auth/google")
        return response

    @router.get("/auth/me")
    async def current_user(user: User = Depends(get_current_user)) -> dict:
        return _serialize_user(user)

    @router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
    async def logout() -> Response:
        response = Response(status_code=status.HTTP_204_NO_CONTENT)
        response.delete_cookie(SESSION_COOKIE, path="/", domain=settings.cookie_domain)
        return response

    @router.get("/users")
    async def list_users(
        user: User = Depends(get_current_user), repository: UserRepository = Depends(get_repository)
    ) -> list[dict]:
        try:
            users = await ListUsersUseCase(repository).execute(user.user_id)
        except UnauthorizedUserListError as error:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from error
        return [_serialize_user_output(item) for item in users]

    return router


def _serialize_user(user: User) -> dict:
    return {
        "id": str(user.user_id),
        "email": user.email.value,
        "role": user.role.value,
        "name": user.name,
        "last_name": user.last_name,
    }


def _serialize_user_output(user: UserOutput) -> dict:
    return {
        "id": str(user.user_id),
        "email": user.email,
        "role": user.role.value,
        "name": user.name,
        "last_name": user.last_name,
    }
