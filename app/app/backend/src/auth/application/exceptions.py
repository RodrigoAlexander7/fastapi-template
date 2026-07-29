class AuthApplicationError(Exception):
    """Base exception for application use cases."""


class UserAlreadyExistsError(AuthApplicationError):
    """Raised when registering an email that already belongs to a user."""


class EmailAlreadyLinkedError(AuthApplicationError):
    """Raised when an OAuth identity tries to claim another user's email."""


class UnverifiedOAuthEmailError(AuthApplicationError):
    """Raised when a verified OAuth response does not confirm its email address."""


class UserNotFoundError(AuthApplicationError):
    """Raised when a requested user does not exist."""


class UnauthorizedRoleChangeError(AuthApplicationError):
    """Raised when a non-superadmin tries to manage roles."""


class SuperAdminRoleAssignmentError(AuthApplicationError):
    """Raised when attempting to grant the reserved superadmin role."""


class UnauthorizedUserListError(AuthApplicationError):
    """Raised when a regular user tries to list user accounts."""
