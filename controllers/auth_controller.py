from fastapi import APIRouter, Request, Form
from database import connect
from models import user
from helpers import page, redirect, check_csrf, flash


router = APIRouter()


@router.get("/register")
def register_page(request: Request):
    return page(request, "register.html")


@router.post("/register")
def register(
    request: Request,
    name: str = Form(""),
    email: str = Form(""),
    password: str = Form(""),
    role: str = Form(""),
    csrf: str = Form("")
):

    check_csrf(request, csrf)

    try:
        with connect(request.app.state.db_path) as db:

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
def login_page(request: Request):
    return page(request, "login.html")


@router.post("/login")
def login(
    request: Request,
    email: str = Form(""),
    password: str = Form(""),
    csrf: str = Form("")
):

    check_csrf(request, csrf)

    with connect(request.app.state.db_path) as db:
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

    request.session.clear()

    request.session["user_id"] = account["UserId"]

    return redirect("/")


@router.post("/logout")
def logout(
    request: Request,
    csrf: str = Form("")
):

    check_csrf(request, csrf)

    request.session.clear()

    return redirect("/login")