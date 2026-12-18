from flask import Blueprint, request, session, current_app
from database import connect
from models import user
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