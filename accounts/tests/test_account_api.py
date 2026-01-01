from utils.factories import UserFactory
from utils.helpers import TestCaseHelper

login_url = "/api/v1/accounts/auth/login/"
logout_url = "/api/v1/accounts/auth/logout/"
signup = "/api/v1/accounts/signup/"


class TestUserAuth(TestCaseHelper):
    """
    This class contains test cases for user login functionality.
    """

    valid_password = "A.ValidPassword2"

    def test_user_can_login(self):
        """
        Test case to verify that a user can log in successfully.
        """
        user = UserFactory.create()
        user.set_password(self.valid_password)
        user.save()
        response = self.client.post(
            login_url,
            data={"email": user.email, "password": self.valid_password},
        )
        assert "access" in response.data
        assert "refresh" in response.data
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_user_cannot_login_with_wrong_password(self):
        """
        Test case to verify that a user cannot log in with an incorrect password.
        """
        user = UserFactory.create()
        user.set_password(self.valid_password)
        user.save()
        response = self.client.post(
            login_url, data={"email": user.email, "password": "XXXXX_password"}
        )
        self.assertEqual(response.status_code, 401)

    def test_user_cannot_login_with_wrong_email(self):
        """
        Test case to verify that a user cannot log in with an incorrect email.
        """
        user = UserFactory.create()
        user.set_password(self.valid_password)
        user.save()
        response = self.client.post(
            login_url,
            data={"email": "test@example.com", "password": self.valid_password},
        )
        self.assertEqual(response.status_code, 401)

    def test_authenticated_user_can_logout(self):
        """
        Test case to verify that an authenticated user can log out successfully.
        """
        user = UserFactory.create()
        user.set_password(self.valid_password)
        user.save()
        self.authenticate_user(user)
        response = self.client.get(logout_url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.client.logout()


class TestSignupPasswordValidation(TestCaseHelper):
    def test_signup_with_invalid_password_is_rejected(self):
        data = {
            "email": "newuser@example.com",
            "password": "pass",
            "first_name": "New",
            "last_name": "User",
        }
        response = self.client.post(signup, data=data)
        self.assertEqual(response.status_code, 400)
