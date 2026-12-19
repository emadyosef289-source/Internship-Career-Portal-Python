import hashlib
import hmac
import secrets
import sqlite3
import re


def valid_email(email):
    return re.fullmatch(
        r"[^\s@]+@[^\s@]+\.[^\s@]+", email
    ) is not None


def hash_password(password):
    salt = secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 600000
    )

    return salt.hex() + ":" + digest.hex()


def verify_password(password, stored_hash):
    salt, expected = stored_hash.split(":", 1)

    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(),
        bytes.fromhex(salt), 600000
    )

    return hmac.compare_digest(digest.hex(), expected)


def find_by_email(db, email):
    return db.execute(
        "SELECT * FROM Users WHERE Email = ?",
        (email,)
    ).fetchone()


def find_by_id(db, user_id):
    return db.execute(
        "SELECT * FROM Users WHERE UserId = ?",
        (user_id,)
    ).fetchone()


def register(db, name, email, password, role):

    if role not in ("Student", "Recruiter"):
        raise ValueError("Invalid role")

    if not name or not valid_email(email) or len(password) < 8:
        raise ValueError("Invalid registration data")

    if find_by_email(db, email):
        raise ValueError("Email already exists")

    try:
        cursor = db.execute(
            """
            INSERT INTO Users
            (Name, Email, PasswordHash, Role)
            VALUES (?, ?, ?, ?)
            """,
            (name, email, hash_password(password), role)
        )
    except sqlite3.IntegrityError as error:
        raise ValueError("Email already exists") from error

    user_id = cursor.lastrowid

    if role == "Student":
        db.execute(
            "INSERT INTO Students (StudentId) VALUES (?)",
            (user_id,)
        )

    else:
        db.execute(
            "INSERT INTO Recruiters (RecruiterId) VALUES (?)",
            (user_id,)
        )
        
def update_password(db, user_id, new_password):
    if len(new_password) < 8:
        raise ValueError("Password must be at least 8 characters")

    db.execute(
        "UPDATE Users SET PasswordHash = ? WHERE UserId = ?",
        (hash_password(new_password), user_id)
    )