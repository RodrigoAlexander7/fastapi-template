from dataclasses import dataclass

from auth.domain.exceptions.auth_errors import InvalidExternalIdentityError


@dataclass(frozen=True)
class ExternalIdentity:
    """The stable identity asserted by an external OAuth/OpenID provider."""

    provider: str
    subject: str

    def __post_init__(self) -> None:
        provider = self.provider.strip().lower() if isinstance(self.provider, str) else ""
        subject = self.subject.strip() if isinstance(self.subject, str) else ""
        if not provider or not subject:
            raise InvalidExternalIdentityError("Provider and subject are required.")
        object.__setattr__(self, "provider", provider)
        object.__setattr__(self, "subject", subject)

