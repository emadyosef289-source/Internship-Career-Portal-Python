import unittest
import shutil
from unittest.mock import patch
from urllib.parse import urlparse, parse_qs
from app import create_app
from database import connect


class TestIntegrationAuth(unittest.TestCase):

    def setUp(self):
        self.app = create_app("Testing")
        self.client = self.app.test_client()
        self.db_path = self.app.config["DB_PATH"]

        self.addCleanup(shutil.rmtree, self.db_path.parent)

        self.email = "student@test.com"
        self.password = "Test12345"

        self.client.get("/register")

    def csrf(self):
        with self.client.session_transaction() as session:
            return session["csrf"]

    def register(self):
        return self.client.post("/register", data={
            "name": "Test Student",
            "email": self.email,
            "password": self.password,
            "role": "Student",
            "csrf": self.csrf()
        })

    def login(self, password):
        self.client.get("/login")

        return self.client.post("/login", data={
            "email": self.email,
            "password": password,
            "csrf": self.csrf()
        })

    def test_register_page(self):
        response = self.client.get("/register")
        self.assertEqual(response.status_code, 200)

    def test_registration(self):
        response = self.register()
        self.assertEqual(response.status_code, 303)

        with connect(self.db_path) as db:
            account = db.execute(
                "SELECT * FROM Users WHERE Email = ?",
                (self.email,)
            ).fetchone()

        self.assertIsNotNone(account)
        self.assertNotEqual(
            account["PasswordHash"], self.password
        )

    def test_duplicate_registration(self):
        self.register()
        response = self.register()
        self.assertEqual(response.status_code, 200)

    def test_login(self):
        self.register()
        response = self.login(self.password)

        self.assertEqual(response.status_code, 303)

        with self.client.session_transaction() as session:
            self.assertIn("user_id", session)

    def test_wrong_password(self):
        self.register()
        response = self.login("WrongPassword")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"Invalid email or password", response.data
        )

    def test_unknown_account(self):
        response = self.login(self.password)
        self.assertEqual(response.status_code, 200)

    def test_inactive_account(self):
        self.register()

        with connect(self.db_path) as db:
            db.execute("""
                UPDATE Users
                SET AccountStatus = 'Suspended'
                WHERE Email = ?
            """, (self.email,))

        response = self.login(self.password)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Account is not active", response.data)

    def test_logout(self):
        self.register()
        self.login(self.password)
        self.client.get("/")

        response = self.client.post("/logout", data={
            "csrf": self.csrf()
        })

        self.assertEqual(response.status_code, 303)

        with self.client.session_transaction() as session:
            self.assertNotIn("user_id", session)

    def test_forgot_password_page(self):
        response = self.client.get("/forgot-password")
        self.assertEqual(response.status_code, 200)

    @patch("controllers.auth_controller.send_reset_email")
    def test_password_reset(self, mock_email):
        self.register()

        response = self.client.post(
            "/forgot-password", data={
                "email": self.email,
                "csrf": self.csrf()
            }
        )

        self.assertEqual(response.status_code, 303)
        mock_email.assert_called_once()

        link = mock_email.call_args[0][1]
        token = parse_qs(urlparse(link).query)["token"][0]

        response = self.client.get(
            "/reset-password", query_string={"token": token}
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.post(
            "/reset-password", data={
                "token": token,
                "password": "NewPass123",
                "confirm_password": "NewPass123",
                "csrf": self.csrf()
            }
        )

        self.assertEqual(response.status_code, 303)

        response = self.login("NewPass123")
        self.assertEqual(response.status_code, 303)

        response = self.client.get(
            "/reset-password", query_string={"token": token}
        )

        self.assertEqual(response.status_code, 303)

    def test_invalid_reset_token(self):
        response = self.client.get(
            "/reset-password?token=invalid"
        )

        self.assertEqual(response.status_code, 303)

    def test_short_password(self):
        response = self.client.post(
            "/reset-password", data={
                "token": "test",
                "password": "123",
                "confirm_password": "123",
                "csrf": self.csrf()
            }
        )

        self.assertEqual(response.status_code, 200)

    def test_password_mismatch(self):
        response = self.client.post(
            "/reset-password", data={
                "token": "test",
                "password": "Password123",
                "confirm_password": "Different123",
                "csrf": self.csrf()
            }
        )

        self.assertEqual(response.status_code, 200)

    def test_invalid_reset_submission(self):
        response = self.client.post(
            "/reset-password", data={
                "token": "invalid",
                "password": "Password123",
                "confirm_password": "Password123",
                "csrf": self.csrf()
            }
        )

        self.assertEqual(response.status_code, 303)


if __name__ == "__main__":
    unittest.main()