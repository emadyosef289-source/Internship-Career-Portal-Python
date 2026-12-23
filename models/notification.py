def create(db, user_id, message):
    db.execute("""
        INSERT INTO Notifications (UserId, Message)
        VALUES (?, ?)
    """, (user_id, message))


def get_all(db, user_id):
    return db.execute("""
        SELECT * FROM Notifications
        WHERE UserId = ?
        ORDER BY CreatedAt DESC, NotificationId DESC
    """, (user_id,)).fetchall()


def mark_as_read(db, notification_id, user_id):
    db.execute("""
        UPDATE Notifications
        SET IsRead = 1
        WHERE NotificationId = ? AND UserId = ?
    """, (notification_id, user_id))