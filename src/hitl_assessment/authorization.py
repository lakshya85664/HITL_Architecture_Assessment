
"""Backend authorization for human approval decisions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reviewer:
    reviewer_id: str
    roles: frozenset[str]
    authenticated: bool


class AuthorizationError(Exception):
    """Raised when a reviewer is not authorized."""


def authorize_reviewer(
    reviewer: Reviewer,
    required_role: str,
) -> bool:
    """Verify authentication and role permissions."""

    if not reviewer.reviewer_id.strip():
        raise AuthorizationError("Reviewer identity is required.")

    if not reviewer.authenticated:
        raise AuthorizationError("Reviewer is not authenticated.")

    if required_role not in reviewer.roles:
        raise AuthorizationError(
            f"Reviewer lacks required role: {required_role}"
        )

    return True
