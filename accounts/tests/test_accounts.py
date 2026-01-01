from utils.helpers import TestCaseHelper


class TestAccountSignupAPI(TestCaseHelper):
    def test_signup_success(self):
        data = {
            "email": "signup@example.com",
            "password": "AValidPassword25@",
            "first_name": "John",
            "last_name": "Doe",
        }

        response = self.client.post("/api/v1/accounts/signup/", data)
        self.assertEqual(response.status_code, 201)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
