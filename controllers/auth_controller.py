import os
from email_service import send_reset_email
from urllib.parse import urlencode
from flask import Blueprint, request, session, current_app
from database import connect
from models import user, password_reset
from helpers import page, redirect, check_csrf, flash

router = Blueprint("auth", __name__)


@router.get("/register")
def register_page():
    return page(request, "register.html")


@router.post("/register")
def register():
    name = request.form.get("name", "")
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    role = request.form.get("role", "")
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    try:
        with connect(current_app.config["DB_PATH"]) as db:
            user.register(
                db,
                name.strip(),
                email.strip().lower(),
                password,
                role
            )

    except ValueError as error:
        return page(
            request,
            "register.html",
            error=str(error)
        )

    flash(request, "Account created successfully")

    return redirect("/login")


@router.get("/login")
def login_page():
    return page(request, "login.html")


@router.post("/login")
def login():
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:
        account = user.find_by_email(
            db,
            email.strip().lower()
        )

    if account is None or not user.verify_password(
        password,
        account["PasswordHash"]
    ):
        return page(
            request,
            "login.html",
            error="Invalid email or password"
        )

    if account["AccountStatus"] != "Active":
        return page(
            request,
            "login.html",
            error="Account is not active"
        )

    session.clear()

    session["user_id"] = account["UserId"]
    session.permanent = True

    return redirect("/")


@router.post("/logout")
def logout():
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    session.clear()

    return redirect("/login")


@router.get("/forgot-password")
def forgot_password_page():
    return page(request, "forgot_password.html")


@router.post("/forgot-password")
def forgot_password():
    email = request.form.get("email", "").strip().lower()
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    token = None

    with connect(current_app.config["DB_PATH"]) as db:
        db.execute("BEGIN IMMEDIATE")

    account = user.find_by_email(db, email)

    if account is not None and account["AccountStatus"] == "Active":
        if password_reset.can_request_reset(db, account["UserId"]):
            token = password_reset.create_reset_token(db, account["UserId"])

    if token is not None:
        if os.environ.get("HTTPS_ENABLED") == "1":
            reset_link = "https://127.0.0.1:8000/reset-password?"
    else:
        reset_link = "http://127.0.0.1:8000/reset-password?"

    reset_link += urlencode({"token": token})

    try:
        send_reset_email(email, reset_link)
    except Exception:
            current_app.logger.error("Reset email delivery failed")

    flash(request, "If the email exists, a reset link will be sent")

    return redirect("/forgot-password")


@router.get("/reset-password")
def reset_password_page():
    token = request.args.get("token", "")

    with connect(current_app.config["DB_PATH"]) as db:
        record = password_reset.find_valid_token(db, token)

    if record is None:
        flash(request, "Invalid or expired reset link")
        return redirect("/forgot-password")

    return page(
        request,
        "reset_password.html",
        token=token
    )


@router.post("/reset-password")
def reset_password():
    token = request.form.get("token", "")
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    if len(password) < 8:
        return page(
            request,
            "reset_password.html",
            token=token,
            error="Password must be at least 8 characters"
        )

    if password != confirm_password:
        return page(
            request,
            "reset_password.html",
            token=token,
            error="Passwords do not match"
        )

    with connect(current_app.config["DB_PATH"]) as db:
        db.execute("BEGIN IMMEDIATE")

        record = password_reset.find_valid_token(db, token)

        if record is None:
            flash(request, "Invalid or expired reset link")
            return redirect("/forgot-password")

        user.update_password(
            db,
            record["UserId"],
            password
        )

        password_reset.mark_token_used(
            db,
            record["TokenId"]
        )

    session.clear()

    flash(request, "Password changed successfully")

    return redirect("/login")