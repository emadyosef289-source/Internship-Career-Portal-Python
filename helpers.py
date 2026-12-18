import secrets
from flask import session, current_app, abort, render_template
from flask import redirect as flask_redirect
from database import connect
from models import user


def redirect(url):
    return flask_redirect(url, code=303)


def current_user(request):
    user_id = session.get("user_id")

    if user_id is None:
        return None

    with connect(current_app.config["DB_PATH"]) as db:
        account = user.find_by_id(db, user_id)

    if account is None or account["AccountStatus"] != "Active":
        return None

    return account


def require_role(request, role):
    account = current_user(request)

    if account is None:
       abort(401, "Please log in first")

    if account["Role"] != role:
       abort(403, "Access denied") 

    return account["UserId"]


def page(request, template, **context):

    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)

    return render_template(
        template,
        user=current_user(request),
        csrf=session["csrf"],
        message=session.pop("message", ""),
        **context
    )

def check_csrf(request, token):
    expected = session.get("csrf", "")

    if not expected or not isinstance(token, str) or not secrets.compare_digest(expected, token):
        abort(403, "Invalid form token")

def flash(request, message):
    session["message"] = message