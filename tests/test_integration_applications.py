import unittest
import shutil
from io import BytesIO
from pathlib import Path
from datetime import date, timedelta
from app import create_app
from database import connect


class TestIntegrationApplications(unittest.TestCase):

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

            listing = db.execute("""
                SELECT ListingId FROM InternshipListings
                WHERE CompanyId = ?
                LIMIT 1
            """, (self.company_id,)).fetchone()

            self.listing_id = listing["ListingId"]

            cursor = db.execute("""
                INSERT INTO Users
                (Name, Email, PasswordHash, Role, AccountStatus)
                VALUES (?, ?, ?, ?, ?)
            """, (
                "Test Student",
                "student@test.com",
                "test-password",
                "Student",
                "Active"
            ))

            self.student_id = cursor.lastrowid

            db.execute("""
                INSERT INTO Students (StudentId)
                VALUES (?)
            """, (self.student_id,))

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

        self.login_as(self.student_id)

        self.pdf = b"%PDF-1.4\nTest CV\n%%EOF"

    def login_as(self, user_id):
        with self.client.session_transaction() as session:
            session["user_id"] = user_id
            session["csrf"] = "test-token"

    def upload_cv(self):
        response = self.client.post(
            "/student/cv/upload",
            data={
                "file": (BytesIO(self.pdf), "cv.pdf"),
                "csrf": "test-token"
            },
            content_type="multipart/form-data"
        )

        self.assertEqual(response.status_code, 303)

    def apply(self):
        self.login_as(self.student_id)
        self.upload_cv()

        response = self.client.post(
            f"/applications/apply/{self.listing_id}",
            data={
                "cover_note": "Interested in this internship",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT ApplicationId FROM Applications
                WHERE StudentId = ? AND ListingId = ?
            """, (
                self.student_id,
                self.listing_id
            )).fetchone()

        self.assertIsNotNone(record)

        return record["ApplicationId"]

    def test_applications_page(self):
        response = self.client.get("/applications")
        self.assertEqual(response.status_code, 200)

    def test_listing_details(self):
        response = self.client.get(
            f"/internships/{self.listing_id}"
        )

        self.assertEqual(response.status_code, 200)

    def test_missing_listing_details(self):
        response = self.client.get("/internships/999999")
        self.assertEqual(response.status_code, 404)

    def test_apply(self):
        application_id = self.apply()

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT Status FROM Applications
                WHERE ApplicationId = ?
            """, (application_id,)).fetchone()

            notice = db.execute("""
                SELECT * FROM Notifications
                WHERE UserId = ?
            """, (self.recruiter_id,)).fetchone()

        self.assertEqual(record["Status"], "Applied")
        self.assertIsNotNone(notice)

    def test_apply_without_cv(self):
        response = self.client.post(
            f"/applications/apply/{self.listing_id}",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT * FROM Applications
                WHERE StudentId = ?
            """, (self.student_id,)).fetchone()

        self.assertIsNone(record)

    def test_duplicate_application(self):
        self.apply()

        response = self.client.post(
            f"/applications/apply/{self.listing_id}",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            count = db.execute("""
                SELECT COUNT(*) FROM Applications
                WHERE StudentId = ? AND ListingId = ?
            """, (
                self.student_id,
                self.listing_id
            )).fetchone()[0]

        self.assertEqual(count, 1)

    def test_withdraw(self):
        application_id = self.apply()

        response = self.client.post(
            f"/applications/{application_id}/withdraw",
            data={"csrf": "test-token"}
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT Status FROM Applications
                WHERE ApplicationId = ?
            """, (application_id,)).fetchone()

        self.assertEqual(record["Status"], "Withdrawn")

        self.login_as(self.recruiter_id)

        response = self.client.get(
            f"/recruiter/applications/{application_id}/cv"
        )

        self.assertEqual(response.status_code, 404)

    def test_invalid_withdraw(self):
        response = self.client.post(
            "/applications/999999/withdraw",
            data={"csrf": "test-token"},
            follow_redirects=True
        )

        self.assertIn(
            b"Unable to withdraw application",
            response.data
        )

    def test_view_applicants(self):
        self.apply()
        self.login_as(self.recruiter_id)

        response = self.client.get(
            f"/recruiter/listings/{self.listing_id}/applicants"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Test Student", response.data)

    def test_missing_applicants_listing(self):
        self.login_as(self.recruiter_id)

        response = self.client.get(
            "/recruiter/listings/999999/applicants"
        )

        self.assertEqual(response.status_code, 404)

    def test_download_applicant_cv(self):
        application_id = self.apply()
        self.login_as(self.recruiter_id)

        response = self.client.get(
            f"/recruiter/applications/{application_id}/cv"
        )

        try:
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data, self.pdf)
        finally:
            response.close()

    def test_missing_applicant_cv(self):
        self.login_as(self.recruiter_id)

        response = self.client.get(
            "/recruiter/applications/999999/cv"
        )

        self.assertEqual(response.status_code, 404)

    def test_update_status(self):
        application_id = self.apply()
        self.login_as(self.recruiter_id)

        response = self.client.post(
            f"/recruiter/applications/{application_id}/status",
            data={
                "status": "Shortlisted",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT Status FROM Applications
                WHERE ApplicationId = ?
            """, (application_id,)).fetchone()

            history = db.execute("""
                SELECT * FROM ApplicationStatusHistory
                WHERE ApplicationId = ?
            """, (application_id,)).fetchone()

        self.assertEqual(record["Status"], "Shortlisted")
        self.assertIsNotNone(history)

    def test_invalid_status(self):
        application_id = self.apply()
        self.login_as(self.recruiter_id)

        response = self.client.post(
            f"/recruiter/applications/{application_id}/status",
            data={
                "status": "Invalid",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT Status FROM Applications
                WHERE ApplicationId = ?
            """, (application_id,)).fetchone()

        self.assertEqual(record["Status"], "Applied")

    def test_schedule_interview(self):
        application_id = self.apply()
        self.login_as(self.recruiter_id)

        interview_date = str(
            date.today() + timedelta(days=5)
        )

        response = self.client.post(
            f"/recruiter/applications/{application_id}/interview",
            data={
                "date": interview_date,
                "time": "12:00",
                "mode": "In Person",
                "location": "Cairo",
                "notes": "Technical interview",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT * FROM Interviews
                WHERE ApplicationId = ?
            """, (application_id,)).fetchone()

        self.assertIsNotNone(record)

        self.login_as(self.student_id)

        response = self.client.get("/student/interviews")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Cairo", response.data)

    def test_invalid_interview(self):
        application_id = self.apply()
        self.login_as(self.recruiter_id)

        response = self.client.post(
            f"/recruiter/applications/{application_id}/interview",
            data={
                "date": "",
                "time": "",
                "mode": "Invalid",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT * FROM Interviews
                WHERE ApplicationId = ?
            """, (application_id,)).fetchone()

        self.assertIsNone(record)


if __name__ == "__main__":
    unittest.main()