class AuthDomainError(ValueError):
    """Base exception for broken authentication-domain invariants."""


class InvalidEmailError(AuthDomainError):
    """Raised when an email address is empty or malformed."""


class InvalidExternalIdentityError(AuthDomainError):
    """Raised when an OAuth provider or subject identifier is empty."""


class CannotDemoteSuperAdminError(AuthDomainError):
    """Raised when an immutable superadmin role would be removed."""
