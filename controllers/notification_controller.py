from flask import Blueprint, request, abort
from repositories import notification_repository
from helpers import page, current_user, check_csrf, redirect


router = Blueprint(
    "notifications",
    __name__,
    url_prefix="/notifications"
)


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

    notifications = notification_repository.get_all(
        user_id
    )

    return page(
        request,
        "notifications.html",
        notifications=notifications
    )


@router.post("/<int:notification_id>/read")
def mark_read(notification_id):

    user_id = notification_user()

    csrf = request.form.get("csrf", "")
    check_csrf(request, csrf)

    notification_repository.mark_as_read(
        notification_id, user_id
    )

    return redirect("/notifications")
@router.post("/read-all")
def read_all():

    user_id = notification_user()

    csrf = request.form.get("csrf", "")
    check_csrf(request, csrf)

    notification_repository.mark_all_read(user_id)

    return redirect("/notifications")
