import logging

import factory
import pytest
from django.conf import settings
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

logger = logging.getLogger(__name__)


@pytest.mark.django_db(transaction=True)
class TestCaseHelper:

    client = APIClient()
    api_version = settings.REST_FRAMEWORK["DEFAULT_VERSION"]
    password = "A.ValidPassword25"

    def setup_method(self):
        # Ensure no auth headers leak between tests
        self.client = APIClient()

    def authenticate_user(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}"
        )

    def assert_response_status(self, response, status_code):
        assert response.status_code == status_code, response.content

    def assert_response_data(self, response, expected_data):
        assert response.data == expected_data, response.data

    def assert_response_errors(self, response, expected_errors):
        assert response.data["errors"] == expected_errors, response.data["errors"]

    def assert_response_error_message(self, response, expected_error_message):
        assert (
            response.data["errors"][0]["message"] == expected_error_message
        ), response.data["errors"][0]["message"]

    def assertEqual(self, actual, expected):
        assert actual == expected, f"{actual} != {expected}"

    def assertTrue(self, actual):
        assert actual, f"{actual} is not True"

    def assertFalse(self, actual):
        assert not actual, f"{actual} is not False"

    def assertIn(self, key, container):
        assert key in container, f"{key} not in {container}"

    def assertNone(self, actual):
        assert actual is None, f"{actual} is not None"

    def assertNotNone(self, actual):
        assert actual is not None, f"{actual} is None"

    def assertIsNotNone(self, actual):
        assert actual is not None, f"{actual} is None"

    def assertGreaterEqual(self, actual, expected):
        assert actual >= expected, f"{actual} is not >= {expected}"

    def assertLessEqual(self, actual, expected):
        assert actual <= expected, f"{actual} is not <= {expected}"

    def assertGreater(self, actual, expected):
        assert actual > expected, f"{actual} is not > {expected}"

    def assertLess(self, actual, expected):
        assert actual < expected, f"{actual} is not < {expected}"

    @staticmethod
    def get_test_data(
        serializer,
        factory_class,
        set_specific_field={},
        traits={},
        raise_exception=True,
    ):
        """
        Get test data from the factory
        """
        try:
            data = factory.build(dict, FACTORY_CLASS=factory_class, **traits)
            data.update(set_specific_field)
            serializer = serializer(data=data)
            serializer.is_valid(raise_exception=raise_exception)
        except Exception as e:
            logger.exception(f"An exception occured while generating test data: {e}")
            raise e
        remove_null_values = lambda data: {
            key: value for key, value in data.items() if value is not None
        }
        return remove_null_values(serializer.validated_data)

    @staticmethod
    def remove_unwanted_fields(data, fields_to_remove):
        return {
            key: value for key, value in data.items() if key not in fields_to_remove
        }

    @staticmethod
    def remove_unwanted_field_batch(data_arr, fields_to_remove):
        return [
            {key: value for key, value in data.items() if key not in fields_to_remove}
            for data in data_arr
        ]

    @staticmethod
    def get_test_data_batch(serializer, factory_class, traits={}, size=1):
        """
        Get test data from the factory
        """
        try:
            data = factory.build_batch(
                dict, size, FACTORY_CLASS=factory_class, **traits
            )
            serializer = serializer(data=data, many=True)
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            logger.exception(f"An exception occured while generating test data: {e}")
            raise e
        remove_null_values = lambda data: {
            key: value for key, value in data.items() if value is not None
        }
        return [remove_null_values(d) for d in serializer.validated_data]

    def get_authenticated_client(self, user) -> APIClient:
        refresh = RefreshToken.for_user(user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
        return client
