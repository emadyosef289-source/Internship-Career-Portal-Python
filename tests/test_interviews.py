import unittest
import sqlite3
from pathlib import Path
from models import interview


class TestInterviews(unittest.TestCase):

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.executescript(
            Path("schema.sql").read_text(encoding="utf-8")
        )

    def tearDown(self):
        self.db.close()

    def test_no_interviews(self):
        result = interview.get_student_interviews(self.db, 1)
        self.assertEqual(len(result), 0)

    def test_unknown_student(self):
        result = interview.get_student_interviews(self.db, 999)
        self.assertEqual(len(result), 0)