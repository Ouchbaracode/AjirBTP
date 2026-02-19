"""
AjirBTP — Session Helper
Manages user session state (login, logout, current user).
"""

class SessionManager:
    """Simple in-memory session manager."""
    current_user = None

    @classmethod
    def login(cls, user_data: dict):
        """Set the current logged-in user."""
        cls.current_user = user_data

    @classmethod
    def logout(cls):
        """Clear the current user."""
        cls.current_user = None

    @classmethod
    def get_current_user(cls) -> dict | None:
        """Return current user dict or None."""
        return cls.current_user

    @classmethod
    def is_authenticated(cls) -> bool:
        """Check if a user is logged in."""
        return cls.current_user is not None

    @classmethod
    def get_user_id(cls) -> str | None:
        """Helper to get current user ID safe-ly."""
        if cls.current_user:
            return cls.current_user.get("uid")
        return None

