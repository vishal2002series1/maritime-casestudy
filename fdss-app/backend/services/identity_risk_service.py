"""Identity and risk service facade for prototype."""
from __future__ import annotations

from backend.config import ROLES, ROLE_ACCESS


def get_role_context(role: str) -> dict:
    return {
        "role": role,
        "allowed": ROLE_ACCESS,
        "known_roles": ROLES,
    }
