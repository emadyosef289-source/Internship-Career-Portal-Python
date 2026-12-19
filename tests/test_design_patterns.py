import unittest
from unittest.mock import patch
from listing_strategy import get_strategy
from email_service import send_reset_email


class TestDesignPatterns(unittest.TestCase):

    def setUp(self):
        self.listings = [
            {"Title": "Web Developer", "Deadline": "2027-01-20"},
            {"Title": "AI Intern", "Deadline": "2027-01-10"}
        ]

    def test_default_sorting(self):
        result = get_strategy("").sort(self.listings)
        self.assertEqual(result, self.listings)

    def test_alphabetical_sorting(self):
        result = get_strategy("alphabetical").sort(self.listings)
        self.assertEqual(result[0]["Title"], "AI Intern")

    def test_deadline_sorting(self):
        result = get_strategy("deadline").sort(self.listings)
        self.assertEqual(result[0]["Deadline"], "2027-01-10")

    @patch("email_service.GmailAdapter.send")
    def test_email_adapter(self, mock_send):
        send_reset_email("student@example.com", "reset-link")
        mock_send.assert_called_once()


if __name__ == "__main__":
    unittest.main()