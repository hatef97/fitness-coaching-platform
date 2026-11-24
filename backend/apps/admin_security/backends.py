from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.views.decorators.debug import sensitive_variables

from apps.accounts.models import User
from apps.accounts.validation import canonical_email


def administrator_eligible(user):
    return (user.is_authenticated and user.is_active and user.is_staff
            and user.account_category == User.Category.ADMINISTRATOR
            and user.has_usable_password()
            and user.password.startswith("argon2$"))


class AdministratorBackend(ModelBackend):
    @sensitive_variables()
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            email = canonical_email(username or kwargs.get("email", ""))
        except ValidationError:
            make_password(password or "")
            return None
        try:
            user = User.objects.get_by_natural_key(email)
        except User.DoesNotExist:
            make_password(password or "")
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def user_can_authenticate(self, user):
        return super().user_can_authenticate(user) and administrator_eligible(user)
