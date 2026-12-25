import unittest

from app import create_app


class AuthRoutesTestCase(unittest.TestCase):
    def setUp(self):
        app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        })
        self.client = app.test_client()

    def test_logout_redirects_to_login(self):
        response = self.client.post("/logout")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/login")

    def test_login_page_is_available(self):
        response = self.client.get("/login")

        self.assertEqual(response.status_code, 200)
        self.assertIn("PC CLUB", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
