# pyrefly: ignore [missing-import]
from backend.src.Models.models import get_user_by_username, get_user_by_id
# pyrefly: ignore [missing-import]
from backend.src.Models.modelUtils import get_client_by_user_id
# pyrefly: ignore [missing-import]
from backend.src.Security.security import verify_password


class AccountDisabledError(Exception):
    """Exception raised when an inactive client tries to log in."""
    pass


def authenticate_user(conn, username_or_email, password):
    """
    Authenticate a user by validating their password against their PBKDF2 hash.
    Supports login via Account Username or Email Address.
    If the user is a client, we also check if their account status is active.
    
    Returns a dict session payload on success, or None on invalid credentials.
    Raises AccountDisabledError if the client account is disabled.
    """
    user = get_user_by_username(conn, username_or_email)
    if not user:
        # Fallback: check if input matches a client email address
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM clients WHERE email = ? LIMIT 1;", (username_or_email,))
        row = cursor.fetchone()
        if row:
            user = get_user_by_id(conn, row["user_id"])

    if not user:
        return None

    if not verify_password(user["password_hash"], password):
        return None

    # For client roles, verify if they are active in the clients table
    if user["role"] == "client":
        client = get_client_by_user_id(conn, user["id"])
        if client and not client["is_active"]:
            raise AccountDisabledError(
                "Access Denied: Your client account has been deactivated by the Super Admin."
            )

    return {
        "user_id": user["id"],
        "username": user["username"],
        "role": user["role"]
    }
