import unittest
import shutil
from pathlib import Path
from app import create_app
from database import connect


class TestRequirementsEvolution(unittest.TestCase):

    def setUp(self):
        self.app = create_app("Testing")
        self.client = self.app.test_client()
        self.db_path = self.app.config["DB_PATH"]

        self.addCleanup(shutil.rmtree, self.db_path.parent)

        with connect(self.db_path) as db:

            db.executescript(
                Path("seed_data.sql").read_text(encoding="utf-8")
            )

            cursor = db.execute("""
                INSERT INTO Users
                (Name, Email, PasswordHash, Role, AccountStatus)
                VALUES (?, ?, ?, ?, ?)
            """, (
                "Test Student",
                "studentbonus@test.com",
                "test-password",
                "Student",
                "Active"
            ))

            self.student_id = cursor.lastrowid

            db.execute("""
                INSERT INTO Students (StudentId)
                VALUES (?)
            """, (self.student_id,))

            listing = db.execute("""
                SELECT ListingId, Title
                FROM InternshipListings
                LIMIT 1
            """).fetchone()

            self.listing_id = listing["ListingId"]
            self.title = listing["Title"]

        with self.client.session_transaction() as session:
            session["user_id"] = self.student_id
            session["csrf"] = "test-token"

    def save_listing(self):

        response = self.client.post(
            f"/internships/{self.listing_id}/save",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 303)

    def test_save_internship(self):

        self.save_listing()

        with connect(self.db_path) as db:
            saved = db.execute("""
                SELECT * FROM SavedInternships
                WHERE StudentId = ? AND ListingId = ?
            """, (
                self.student_id,
                self.listing_id
            )).fetchone()

        self.assertIsNotNone(saved)

    def test_view_saved_internships(self):

        self.save_listing()

        response = self.client.get("/internships/saved")

        self.assertEqual(response.status_code, 200)
        self.assertIn(self.title.encode(), response.data)

    def test_remove_saved_internship(self):

        self.save_listing()

        response = self.client.post(
            f"/internships/{self.listing_id}/remove",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            saved = db.execute("""
                SELECT * FROM SavedInternships
                WHERE StudentId = ? AND ListingId = ?
            """, (
                self.student_id,
                self.listing_id
            )).fetchone()

        self.assertIsNone(saved)

    def test_duplicate_saved_internship(self):

        self.save_listing()
        self.save_listing()

        with connect(self.db_path) as db:
            count = db.execute("""
                SELECT COUNT(*) FROM SavedInternships
                WHERE StudentId = ? AND ListingId = ?
            """, (
                self.student_id,
                self.listing_id
            )).fetchone()[0]

        self.assertEqual(count, 1)

    def test_invalid_save_csrf(self):

        response = self.client.post(
            f"/internships/{self.listing_id}/save",
            data={"csrf": "wrong-token"}
        )

        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()