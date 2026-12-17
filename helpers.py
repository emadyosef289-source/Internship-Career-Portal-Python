import secrets
from fastapi import HTTPException
from fastapi.responses import RedirectResponse
from database import connect
from models import user


def redirect(url):
    return RedirectResponse(url, status_code=303)


def current_user(request):
    user_id = request.session.get("user_id")

    if user_id is None:
        return None

    with connect(request.app.state.db_path) as db:
        account = user.find_by_id(db, user_id)

    if account is None or account["AccountStatus"] != "Active":
        return None

    return account


def require_role(request, role):
    account = current_user(request)

    if account is None:
        raise HTTPException(401, "Please log in first")

    if account["Role"] != role:
        raise HTTPException(403, "Access denied")

    return account["UserId"]


def page(request, template, **context):

    if "csrf" not in request.session:
        request.session["csrf"] = secrets.token_urlsafe(32)

    return request.app.state.templates.TemplateResponse(
        request=request,
        name=template,
        context={
            "user": current_user(request),
            "csrf": request.session["csrf"],
            "message": request.session.pop("message", ""),
            **context
        }
    )


def check_csrf(request, token):
    expected = request.session.get("csrf", "")

    if not expected or not secrets.compare_digest(expected, token):
        raise HTTPException(403, "Invalid form token")


def flash(request, message):
    request.session["message"] = message