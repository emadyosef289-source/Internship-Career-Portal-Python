from flask import Blueprint, request, current_app

from database import connect
from models import notification
from helpers import page, require_role, check_csrf, redirect


router = Blueprint("notifications", __name__,
                   url_prefix="/notifications")


@router.get("")
def index():
    user_id = require_role(request, "Student")

    with connect(current_app.config["DB_PATH"]) as db:
        notifications = notification.get_all(db, user_id)

    return page(request, "notifications.html",
                notifications=notifications)


@router.post("/<int:notification_id>/read")
def mark_read(notification_id):
    user_id = require_role(request, "Student")

    csrf = request.form.get("csrf", "")
    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:
        notification.mark_as_read(db, notification_id, user_id)

    return redirect("/notifications")