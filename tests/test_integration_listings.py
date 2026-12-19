import unittest
import shutil
from datetime import date, timedelta
from pathlib import Path
from app import create_app
from database import connect


class TestIntegrationListings(unittest.TestCase):

    def setUp(self):
        self.app = create_app("Testing")
        self.client = self.app.test_client()
        self.db_path = self.app.config["DB_PATH"]

        self.addCleanup(shutil.rmtree, self.db_path.parent)

        with connect(self.db_path) as db:
            db.executescript(
                Path("seed_data.sql").read_text(encoding="utf-8")
            )

            company = db.execute("""
                SELECT CompanyId FROM CompanyProfiles
                LIMIT 1
            """).fetchone()

            self.company_id = company["CompanyId"]

            cursor = db.execute("""
                INSERT INTO Users
                (Name, Email, PasswordHash, Role, AccountStatus)
                VALUES (?, ?, ?, ?, ?)
            """, (
                "Test Recruiter",
                "recruiter@test.com",
                "test-password",
                "Recruiter",
                "Active"
            ))

            self.recruiter_id = cursor.lastrowid

            db.execute("""
                INSERT INTO Recruiters
                (RecruiterId, CompanyId)
                VALUES (?, ?)
            """, (
                self.recruiter_id,
                self.company_id
            ))

        with self.client.session_transaction() as session:
            session["user_id"] = self.recruiter_id
            session["csrf"] = "test-token"

        today = date.today()

        self.data = {
            "title": "Integration Test Intern",
            "description": "Python internship",
            "location": "Cairo",
            "eligibility": "University students",
            "skills": "Python",
            "job_type": "Full-time",
            "start_date": str(today + timedelta(days=30)),
            "end_date": str(today + timedelta(days=90)),
            "deadline": str(today + timedelta(days=15)),
            "csrf": "test-token"
        }    



    def create_listing(self):
        response = self.client.post(
            "/recruiter/listings/new",
            data=self.data
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            listing = db.execute("""
                SELECT ListingId
                FROM InternshipListings
                WHERE Title = ? AND CompanyId = ?
            """, (
                self.data["title"],
                self.company_id
            )).fetchone()

        self.assertIsNotNone(listing)
        return listing["ListingId"]

    def test_view_listings(self):
        response = self.client.get("/recruiter/listings")
        self.assertEqual(response.status_code, 200)

    def test_new_listing_page(self):
        response = self.client.get("/recruiter/listings/new")
        self.assertEqual(response.status_code, 200)

    def test_create_listing(self):
        self.create_listing()

    def test_invalid_listing(self):
        self.data["title"] = ""

        response = self.client.post(
            "/recruiter/listings/new",
            data=self.data
        )

        self.assertEqual(response.status_code, 200)

        with connect(self.db_path) as db:
            listing = db.execute("""
                SELECT ListingId FROM InternshipListings
                WHERE Title = ''
            """).fetchone()

        self.assertIsNone(listing)

    def test_edit_listing_page(self):
        listing_id = self.create_listing()

        response = self.client.get(
            f"/recruiter/listings/{listing_id}/edit"
        )

        self.assertEqual(response.status_code, 200)

    def test_edit_listing(self):
        listing_id = self.create_listing()
        self.data["title"] = "Updated Internship"

        response = self.client.post(
            f"/recruiter/listings/{listing_id}/edit",
            data=self.data
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            listing = db.execute("""
                SELECT Title FROM InternshipListings
                WHERE ListingId = ?
            """, (listing_id,)).fetchone()

        self.assertEqual(
            listing["Title"], "Updated Internship"
        )

    def test_close_listing(self):
        listing_id = self.create_listing()

        response = self.client.post(
            f"/recruiter/listings/{listing_id}/close",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            listing = db.execute("""
                SELECT Status FROM InternshipListings
                WHERE ListingId = ?
            """, (listing_id,)).fetchone()

        self.assertEqual(listing["Status"], "Closed")

    def test_missing_listing(self):
        response = self.client.get(
            "/recruiter/listings/999999/edit"
        )

        self.assertEqual(response.status_code, 404)

    def test_invalid_csrf(self):
        self.data["csrf"] = "wrong-token"

        response = self.client.post(
            "/recruiter/listings/new",
            data=self.data
        )

        self.assertEqual(response.status_code, 403)

    def test_unverified_company(self):
        with connect(self.db_path) as db:
            db.execute("""
                UPDATE CompanyProfiles
                SET VerificationStatus = 'Pending'
                WHERE CompanyId = ?
            """, (self.company_id,))

        response = self.client.get("/recruiter/listings/new")

        self.assertEqual(response.status_code, 303)
        self.assertTrue(
            response.location.endswith("/recruiter/company")
        )


if __name__ == "__main__":
    unittest.main()