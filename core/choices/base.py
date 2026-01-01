from functools import lru_cache

from django.db import models
from django.utils.translation import gettext_lazy as _  # noqa


class BaseTextChoice(models.TextChoices):
    @classmethod
    @lru_cache(maxsize=None)
    def get_choice_list(cls):
        return [choice[0] for choice in cls.choices]
