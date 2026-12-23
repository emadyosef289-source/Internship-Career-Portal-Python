import unittest
import shutil
from io import BytesIO
from datetime import date
from app import create_app
from database import connect


class TestIntegrationStudent(unittest.TestCase):

    def setUp(self):
        self.app = create_app("Testing")
        self.client = self.app.test_client()
        self.db_path = self.app.config["DB_PATH"]

        self.addCleanup(shutil.rmtree, self.db_path.parent)

        self.client.get("/register")

        with self.client.session_transaction() as session:
            csrf = session["csrf"]

        response = self.client.post("/register", data={
            "name": "Test Student",
            "email": "student@test.com",
            "password": "Test12345",
            "role": "Student",
            "csrf": csrf
        })

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            account = db.execute("""
                SELECT UserId FROM Users
                WHERE Email = ?
            """, ("student@test.com",)).fetchone()

            self.student_id = account["UserId"]

        with self.client.session_transaction() as session:
            session["user_id"] = self.student_id
            session["csrf"] = "test-token"

        self.pdf = b"%PDF-1.4\nTest CV\n%%EOF"

    def upload(self):
        response = self.client.post(
            "/student/cv/upload",
            data={
                "file": (BytesIO(self.pdf), "cv.pdf"),
                "csrf": "test-token"
            },
            content_type="multipart/form-data"
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT * FROM CVs
                WHERE StudentId = ?
            """, (self.student_id,)).fetchone()

        self.assertIsNotNone(record)

        return record

    def test_profile_page(self):
        response = self.client.get("/student/profile")
        self.assertEqual(response.status_code, 200)

    def test_update_profile(self):
        response = self.client.post(
            "/student/profile",
            data={
                "major": "Engineering",
                "skills": "Python",
                "graduation_year": str(date.today().year + 2),
                "summary": "Test profile",
                "csrf": "test-token"
            }
        )

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            record = db.execute("""
                SELECT * FROM Students
                WHERE StudentId = ?
            """, (self.student_id,)).fetchone()

        self.assertEqual(record["Major"], "Engineering")
        self.assertEqual(record["Skills"], "Python")

    def test_invalid_graduation_year(self):
        response = self.client.post(
            "/student/profile",
            data={
                "graduation_year": "invalid",
                "csrf": "test-token"
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Invalid graduation year", response.data)

    def test_cv_page(self):
        response = self.client.get("/student/cv")
        self.assertEqual(response.status_code, 200)

    def test_upload_cv(self):
        record = self.upload()

        path = self.app.config["UPLOADS"] / record["FilePath"]

        self.assertTrue(path.is_file())
        self.assertEqual(path.read_bytes(), self.pdf)

    def test_upload_without_file(self):
        response = self.client.post(
            "/student/cv/upload",
            data={"csrf": "test-token"},
            follow_redirects=True
        )

        self.assertIn(b"Select a PDF file", response.data)

    def test_invalid_cv(self):
        response = self.client.post(
            "/student/cv/upload",
            data={
                "file": (BytesIO(b"Invalid file"), "cv.txt"),
                "csrf": "test-token"
            },
            content_type="multipart/form-data",
            follow_redirects=True
        )

        self.assertIn(b"Select a PDF file up to 5 MB", response.data)

    def test_download_cv(self):
        record = self.upload()

        response = self.client.get(
            f"/student/cv/{record['CVId']}/download"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, self.pdf)

        response.close()

    def test_missing_cv(self):
        response = self.client.get(
            "/student/cv/999999/download"
        )

        self.assertEqual(response.status_code, 404)

    def test_missing_cv_file(self):
        record = self.upload()

        path = self.app.config["UPLOADS"] / record["FilePath"]
        path.unlink()

        response = self.client.get(
            f"/student/cv/{record['CVId']}/download"
        )

        self.assertEqual(response.status_code, 404)

    def test_other_student_cv(self):
        record = self.upload()

        response = self.client.post("/register", data={
            "name": "Other Student",
            "email": "other@test.com",
            "password": "Test12345",
            "role": "Student",
            "csrf": "test-token"
        })

        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            account = db.execute("""
                SELECT UserId FROM Users
                WHERE Email = ?
            """, ("other@test.com",)).fetchone()

        with self.client.session_transaction() as session:
            session["user_id"] = account["UserId"]

        response = self.client.get(
            f"/student/cv/{record['CVId']}/download"
        )

        self.assertEqual(response.status_code, 404)

    def test_interviews_page(self):
        response = self.client.get("/student/interviews")
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()