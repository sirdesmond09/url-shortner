import logging
from typing import Any, Dict

from django.utils.translation import gettext as _
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


class CustomAPIException(ValidationError):
    """
    Custom API exception class for handling specific error scenarios.

    Attributes:
        error_code (str): A string representing the error code.
        status_code (int): The HTTP status code for the exception.
        default_bad_request_message (str): Default message for bad requests.
        default_message (str): Default message for general processing errors.
        default_does_not_exists_message (str): Default message for non-existent
        resources.

    Methods:
        __init__(detail=None, code=None): Initializes the exception with a custom
        detail message and status code, defaulting to predefined messages and
        codes if not provided.
    """

    error_code = "UNKNOWN"
    status_code = status.HTTP_400_BAD_REQUEST
    default_bad_request_message = _("Bad request")
    default_message = _(
        "We are unable to process your request at this time. Please try again."
    )
    default_does_not_exists_message = _("Requested resource does not exist")

    def __init__(self, detail=None, code=None):
        if detail is None:
            detail = self.default_message
        if code is None:
            code = self.status_code

        # Store the detail message directly without wrapping it
        self.detail = detail
        super().__init__(detail, code)


def api_exception_handler_updated(exc: Exception, context: Dict[str, Any]) -> Response:
    """
    Custom exception handler for API views.

    Args:
        exc: The exception instance.
        context: Additional context about the exception.

    Returns:
        Response: A DRF Response object with appropriate error details.
    """
    # Handle PlanLimitExceededException from access policies
    if (
        hasattr(exc, "__class__")
        and exc.__class__.__name__ == "PlanLimitExceededException"
    ):
        return Response(
            {
                "error": "PLAN_LIMIT_EXCEEDED",
                "message": str(exc),
                "feature_name": getattr(exc, "feature_name", None),
                "current_limit": getattr(exc, "current_limit", None),
            },
            status=status.HTTP_402_PAYMENT_REQUIRED,
        )

    response = exception_handler(exc, context)
    if response is None:
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return response

    if isinstance(exc, ValidationError):
        error_detail = (
            exc.detail
            if isinstance(exc.detail, dict)
            else {getattr(exc, "error_code", "error"): exc.detail}
        )
        return Response(error_detail, status=response.status_code)

    return response


class AuthFailureException(CustomAPIException):
    """Raised for authentication failures."""

    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "AUTH_FAILURE"
    default_message = "Invalid email or password."


class XSSDetectedException(CustomAPIException):
    """Raised when a potential XSS attack is detected."""

    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "XSS_DETECTED"
    default_message = "Remove scripts or javascript code."
