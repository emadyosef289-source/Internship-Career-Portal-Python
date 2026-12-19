import unittest
import time
import shutil
from pathlib import Path
from app import create_app
from database import connect
from models import user


class TestPerformance(unittest.TestCase):

    def test_search_performance(self):

        app = create_app("Testing")
        db_path = app.config["DB_PATH"]

        self.addCleanup(shutil.rmtree, db_path.parent)

        with connect(db_path) as db:
            db.execute("""
                INSERT INTO Users
                (Name, Email, PasswordHash, Role, AccountStatus)
                VALUES (?, ?, ?, ?, ?)
            """, (
                "Test Student",
                "test@example.com",
                user.hash_password("Test12345"),
                "Student",
                "Active"
            ))

            db.executescript(
                Path("seed_data.sql").read_text(encoding="utf-8")
            )

        client = app.test_client()

        with client.session_transaction() as session:
            session["user_id"] = 1

        successful = 0

        for i in range(100):
            start = time.perf_counter()

            response = client.get(
                "/internships?keyword=Python"
            )

            duration = time.perf_counter() - start

            if response.status_code == 200 and duration <= 2:
                successful += 1

        print("Successful searches:", successful, "/ 100")
        self.assertGreaterEqual(successful, 95)