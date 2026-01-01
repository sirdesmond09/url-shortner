import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class MustHaveUpperCaseCharacter:
    message = _("Password must contain at least one uppercase letter.")

    def validate(self, password: str, user=None):
        if not re.search(r"[A-Z]", password or ""):
            raise ValidationError(self.message)

    def get_help_text(self):
        return str(self.message)


class MustHaveLowerCaseCharacter:
    message = _("Password must contain at least one lowercase letter.")

    def validate(self, password: str, user=None):
        if not re.search(r"[a-z]", password or ""):
            raise ValidationError(self.message)

    def get_help_text(self):
        return str(self.message)


class MustHaveDigit:
    message = _("Password must contain at least one digit.")

    def validate(self, password: str, user=None):
        if not re.search(r"[0-9]", password or ""):
            raise ValidationError(self.message)

    def get_help_text(self):
        return str(self.message)


class MustHaveSpecialCharacter:
    message = _("Password must contain at least one special character.")

    def validate(self, password: str, user=None):
        pattern = r"[!@#$%^&*(),.?\":{}|<>\-_=+\[\]]"
        if not re.search(pattern, password or ""):
            raise ValidationError(self.message)

    def get_help_text(self):
        return str(self.message)

