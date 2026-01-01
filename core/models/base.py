import uuid

from django.db import models


class TimeStampModel(models.Model):
    """
    Base model class with common fields.

    Fields:
        - created_at (datetime): Time at which the model instance was created.
        - updated_at (datetime): Time at which the model instance was last updated.
    """

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class TimeStampUUIDModel(TimeStampModel):
    """
    Base model class with common fields.

    Fields:
        - uid (UUID): Unique identifier for the model.
    """

    uid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True
        ordering = ["-created_at"]
