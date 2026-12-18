import secrets
import hashlib
from datetime import datetime, timedelta, timezone


def create_reset_token(db, user_id):
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)

    db.execute(
        """
        UPDATE PasswordResetTokens
        SET Used = 1
        WHERE UserId = ?
        """,
        (user_id,)
    )

    db.execute(
        """
        INSERT INTO PasswordResetTokens
        (UserId, TokenHash, ExpiresAt)
        VALUES (?, ?, ?)
        """,
        (user_id, token_hash, expires_at.isoformat())
    )

    return token


def find_valid_token(db, token):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    current_time = datetime.now(timezone.utc).isoformat()

    return db.execute(
        """
        SELECT * FROM PasswordResetTokens
        WHERE TokenHash = ?
        AND Used = 0
        AND ExpiresAt > ?
        """,
        (token_hash, current_time)
    ).fetchone()


def mark_token_used(db, token_id):
    db.execute(
        """
        UPDATE PasswordResetTokens
        SET Used = 1
        WHERE TokenId = ?
        """,
        (token_id,)
    )
def can_request_reset(db, user_id):
    current_time = datetime.now(timezone.utc).isoformat()

    result = db.execute("""
        SELECT COUNT(*)
        FROM PasswordResetTokens
        WHERE UserId = ? AND ExpiresAt > ?
    """, (user_id, current_time)).fetchone()

    return result[0] < 3