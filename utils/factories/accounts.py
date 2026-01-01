import factory
import factory.fuzzy

from core.models import User


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    class Params:
        superuser = factory.Trait(
            is_superuser=True,
            is_staff=True,
        )
        is_build = False

    email = factory.Faker("email")
    password = "A.validpassword20@"
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
