import unittest
import sqlite3
from pathlib import Path
from models import password_reset


class TestPasswordReset(unittest.TestCase):

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.executescript(
            Path("schema.sql").read_text(encoding="utf-8")
        )

    def tearDown(self):
        self.db.close()

    def test_create_token(self):
        token = password_reset.create_reset_token(self.db, 1)
        self.assertTrue(token)

    def test_valid_token(self):
        token = password_reset.create_reset_token(self.db, 1)
        result = password_reset.find_valid_token(self.db, token)
        self.assertIsNotNone(result)

    def test_invalid_token(self):
        result = password_reset.find_valid_token(self.db, "wrong")
        self.assertIsNone(result)

    def test_used_token(self):
        token = password_reset.create_reset_token(self.db, 1)
        record = password_reset.find_valid_token(self.db, token)

        password_reset.mark_token_used(self.db, record["TokenId"])

        result = password_reset.find_valid_token(self.db, token)
        self.assertIsNone(result)