from flask import current_app
from database import connect
from models import user, password_reset


def register(name, email, password, role):
    with connect(current_app.config["DB_PATH"]) as db:
        user.register(db, name, email, password, role)


def find_by_email(email):
    with connect(current_app.config["DB_PATH"]) as db:
        return user.find_by_email(db, email)


def find_by_id(user_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return user.find_by_id(db, user_id)


def create_reset_token(email):
    with connect(current_app.config["DB_PATH"]) as db:
        db.execute("BEGIN IMMEDIATE")

        account = user.find_by_email(db, email)

        if account is not None and account["AccountStatus"] == "Active":
            if password_reset.can_request_reset(db, account["UserId"]):
                return password_reset.create_reset_token(
                    db, account["UserId"]
                )

        return None


def find_valid_token(token):
    with connect(current_app.config["DB_PATH"]) as db:
        return password_reset.find_valid_token(db, token)


def reset_password(token, password):
    with connect(current_app.config["DB_PATH"]) as db:
        db.execute("BEGIN IMMEDIATE")

        record = password_reset.find_valid_token(db, token)

        if record is None:
            return False

        user.update_password(db, record["UserId"], password)
        password_reset.mark_token_used(db, record["TokenId"])

        return True