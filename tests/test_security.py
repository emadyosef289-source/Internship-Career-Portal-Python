import unittest
import shutil
from app import create_app
from models import user


class TestSecurity(unittest.TestCase):

    def setUp(self):
        app = create_app("Testing")
        self.client = app.test_client()

        self.addCleanup(
            shutil.rmtree, app.config["DB_PATH"].parent
        )

    def test_password_hashing(self):
        password = "Test12345"
        hashed = user.hash_password(password)

        self.assertNotEqual(password, hashed)

    def test_student_page_without_login(self):
        response = self.client.get("/student/profile")
        self.assertEqual(response.status_code, 401)

    def test_cv_without_login(self):
        response = self.client.get("/student/cv")
        self.assertEqual(response.status_code, 401)

    def test_company_without_login(self):
        response = self.client.get("/recruiter/company")
        self.assertEqual(response.status_code, 401)