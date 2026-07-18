import secrets

from fastapi_sso.sso.google import GoogleSSO
from starlette.requests import Request
from starlette.responses import RedirectResponse

from auth.application.dtos import VerifiedOAuthIdentity


class GoogleSSOClient:
    """FastAPI-SSO adapter that turns a Google callback into plain application data."""

    def __init__(
        self, *, client_id: str, client_secret: str, redirect_uri: str, cookie_secure: bool
    ):
        self._client_id = client_id
        self._client_secret = client_secret
        self._redirect_uri = redirect_uri
        self._cookie_secure = cookie_secure

    def _provider(self) -> GoogleSSO:
        return GoogleSSO(
            client_id=self._client_id,
            client_secret=self._client_secret,
            redirect_uri=self._redirect_uri,
        )

    async def login_redirect(self) -> RedirectResponse:
        async with self._provider() as sso:
            state = secrets.token_urlsafe(32)
            response = await sso.get_login_redirect(state=state)
        response.set_cookie(
            "sso_state",
            state,
            httponly=True,
            secure=self._cookie_secure,
            samesite="lax",
            path="/auth/google",
        )
        return response

    async def verified_identity(self, request: Request) -> VerifiedOAuthIdentity:
        async with self._provider() as sso:
            openid = await sso.verify_and_process(request)
        if openid is None or not openid.id or not openid.email:
            raise ValueError("Google did not return a usable identity.")
        return VerifiedOAuthIdentity(
            provider=openid.provider or "google",
            subject=openid.id,
            email=str(openid.email),
            email_verified=True,
            name=openid.first_name,
            last_name=openid.last_name,
        )
