import uuid

from django.contrib.auth import get_user_model


def test_shared_identity_uses_uuid_without_a_username_or_public_password():
    User = get_user_model()
    user = User(email="person@example.com", account_category="ATHLETE")
    assert isinstance(user.id, uuid.UUID)
    assert User.USERNAME_FIELD == "email"
    assert user.has_usable_password() is False
    assert "username" not in {field.name for field in User._meta.fields}
