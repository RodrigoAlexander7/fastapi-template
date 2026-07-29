from dataclasses import dataclass
import re

from auth.domain.exceptions.auth_errors import InvalidEmailError


@dataclass(frozen=True)
class Email:
    """A normalized email address owned by the domain."""

    value: str

    def __post_init__(self) -> None:
        normalized_value = self.value.strip().lower() if isinstance(self.value, str) else ""
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        if not re.fullmatch(pattern, normalized_value):
            raise InvalidEmailError("Email address is invalid.")
        object.__setattr__(self, "value", normalized_value)
