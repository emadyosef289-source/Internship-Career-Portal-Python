from flask import current_app
from database import connect
from models import notification


def get_all(user_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return notification.get_all(db, user_id)


def mark_as_read(notification_id, user_id):
    with connect(current_app.config["DB_PATH"]) as db:
        notification.mark_as_read(
            db, notification_id, user_id
        )


def mark_all_read(user_id):
    with connect(current_app.config["DB_PATH"]) as db:
        db.execute(
            "UPDATE Notifications SET IsRead = 1 WHERE UserId = ?",
            (user_id,)
        )