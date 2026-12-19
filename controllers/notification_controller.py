from flask import Blueprint, request, current_app, abort

from database import connect
from models import notification
from helpers import page, current_user, check_csrf, redirect


router = Blueprint("notifications", __name__,
                   url_prefix="/notifications")


def notification_user():
    account = current_user(request)

    if account is None:
        abort(401)

    if account["Role"] not in ("Student", "Recruiter"):
        abort(403)

    return account["UserId"]


@router.get("")
def index():
    user_id = notification_user()

    with connect(current_app.config["DB_PATH"]) as db:
        notifications = notification.get_all(db, user_id)

    return page(request, "notifications.html",
                notifications=notifications)


@router.post("/<int:notification_id>/read")
def mark_read(notification_id):
    user_id = notification_user()

    csrf = request.form.get("csrf", "")
    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:
        notification.mark_as_read(db, notification_id, user_id)

    return redirect("/notifications")