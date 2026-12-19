import unittest
import shutil
from pathlib import Path
from app import create_app
from database import connect


class TestIntegrationAdmin(unittest.TestCase):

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
                "Test Admin",
                "admin@test.com",
                "test-password",
                "Admin",
                "Active"
            ))

            self.admin_id = cursor.lastrowid

            db.execute("""
                INSERT INTO Administrators (AdminId)
                VALUES (?)
            """, (self.admin_id,))

            company = db.execute("""
                SELECT CompanyId FROM CompanyProfiles
                LIMIT 1
            """).fetchone()

            self.company_id = company["CompanyId"]

            listing = db.execute("""
                SELECT ListingId FROM InternshipListings
                LIMIT 1
            """).fetchone()

            self.listing_id = listing["ListingId"]

        with self.client.session_transaction() as session:
            session["user_id"] = self.admin_id
            session["csrf"] = "test-token"

    def test_companies_page(self):
        response = self.client.get("/admin/companies")

        self.assertEqual(response.status_code, 200)

    def test_verify_company(self):

        with connect(self.db_path) as db:
            db.execute("""
                UPDATE CompanyProfiles
                SET VerificationStatus = 'Pending'
                WHERE CompanyId = ?
            """, (self.company_id,))

        response = self.client.post(
            f"/admin/companies/{self.company_id}/verify",
            data={
                "status": "Verified",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT VerificationStatus
                FROM CompanyProfiles
                WHERE CompanyId = ?
            """, (self.company_id,)).fetchone()

        self.assertEqual(
            record["VerificationStatus"], "Verified"
        )

    def test_reject_company(self):

        response = self.client.post(
            f"/admin/companies/{self.company_id}/verify",
            data={
                "status": "Rejected",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT VerificationStatus
                FROM CompanyProfiles
                WHERE CompanyId = ?
            """, (self.company_id,)).fetchone()

        self.assertEqual(
            record["VerificationStatus"], "Rejected"
        )

    def test_invalid_company_status(self):

        response = self.client.post(
            f"/admin/companies/{self.company_id}/verify",
            data={
                "status": "Invalid",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT VerificationStatus
                FROM CompanyProfiles
                WHERE CompanyId = ?
            """, (self.company_id,)).fetchone()

        self.assertEqual(
            record["VerificationStatus"], "Verified"
        )

    def test_missing_company(self):

        response = self.client.post(
            "/admin/companies/999999/verify",
            data={
                "status": "Verified",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

    def test_listings_page(self):

        response = self.client.get("/admin/listings")

        self.assertEqual(response.status_code, 200)

    def test_close_listing(self):

        response = self.client.post(
            f"/admin/listings/{self.listing_id}/close",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT Status FROM InternshipListings
                WHERE ListingId = ?
            """, (self.listing_id,)).fetchone()

        self.assertEqual(record["Status"], "Closed")

    def test_missing_listing(self):

        response = self.client.post(
            "/admin/listings/999999/close",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 303)

    def test_invalid_csrf(self):

        response = self.client.post(
            f"/admin/listings/{self.listing_id}/close",
            data={"csrf": "wrong-token"}
        )

        self.assertEqual(response.status_code, 403)

    def test_missing_admin_permissions(self):

        with connect(self.db_path) as db:
            db.execute("""
                DELETE FROM Administrators
                WHERE AdminId = ?
            """, (self.admin_id,))

        response = self.client.get("/admin/companies")
        self.assertEqual(response.status_code, 403)

        response = self.client.get("/admin/listings")
        self.assertEqual(response.status_code, 403)

        response = self.client.post(
            f"/admin/companies/{self.company_id}/verify",
            data={
                "status": "Verified",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 403)

        response = self.client.post(
            f"/admin/listings/{self.listing_id}/close",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()