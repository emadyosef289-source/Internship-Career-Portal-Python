import unittest
import sqlite3
from pathlib import Path
from models import notification


class TestNotifications(unittest.TestCase):

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.executescript(
            Path("schema.sql").read_text(encoding="utf-8")
        )

    def tearDown(self):
        self.db.close()

    def test_create_notification(self):
        notification.create(self.db, 1, "Application accepted")
        self.assertEqual(len(notification.get_all(self.db, 1)), 1)

    def test_empty_notifications(self):
        self.assertEqual(len(notification.get_all(self.db, 1)), 0)

    def test_unread_notification(self):
        notification.create(self.db, 1, "New interview")
        result = notification.get_all(self.db, 1)
        self.assertEqual(result[0]["IsRead"], 0)

    def test_mark_as_read(self):
        notification.create(self.db, 1, "New interview")
        notification.mark_as_read(self.db, 1, 1)
        result = notification.get_all(self.db, 1)
        self.assertEqual(result[0]["IsRead"], 1)

    def test_private_notifications(self):
        notification.create(self.db, 1, "New interview")
        self.assertEqual(len(notification.get_all(self.db, 2)), 0)

    def test_read_permission(self):
        notification.create(self.db, 1, "New interview")
        notification.mark_as_read(self.db, 1, 2)
        result = notification.get_all(self.db, 1)
        self.assertEqual(result[0]["IsRead"], 0)