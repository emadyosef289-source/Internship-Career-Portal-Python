from getpass import getpass
from app import app
from database import connect
from models import user

email = input("Admin email: ").strip().lower()
password = getpass("Admin password: ")

if not user.valid_email(email) or len(password) < 8:
    print("Invalid email or password")

else:
    with connect(app.config["DB_PATH"]) as db:

        if user.find_by_email(db, email):
            print("Email already exists")

        else:
            cursor = db.execute(
                """
                INSERT INTO Users
                (Name, Email, PasswordHash, Role)
                VALUES (?, ?, ?, ?)
                """,
                ("Administrator", email,
                 user.hash_password(password), "Admin")
            )

            db.execute(
                "INSERT INTO Administrators (AdminId) VALUES (?)",
                (cursor.lastrowid,)
            )

            print("Admin created successfully")