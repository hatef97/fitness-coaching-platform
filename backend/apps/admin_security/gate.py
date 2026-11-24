import time

from shared.secrets import decrypt_admin_secret
from .backends import administrator_eligible


def partial_session_valid(request):
    return partial_state_valid(request.user, request.session.get("admin_state", {}))


def partial_state_valid(user, state):
    now = time.time()
    return (administrator_eligible(user)
            and state.get("security_version") == user.admin_security_version
            and state.get("mfa_version") == user.mfa_version
            and isinstance(state.get("password_at"), (int, float))
            and 0 <= now - state["password_at"] < 300)


def verified_session_valid(request):
    user = request.user
    if not administrator_eligible(user) or not user.is_verified():
        return False
    state = request.session.get("admin_state", {})
    now = time.time()
    device = user.otp_device
    if not (state.get("security_version") == user.admin_security_version
            and state.get("mfa_version") == user.mfa_version
            and device.issued_mfa_version == user.mfa_version
            and device.confirmed and device.user_id == user.pk
            and state.get("verified_at") is not None
            and 0 <= now - state.get("password_at", 0) < 28800
            and 0 <= now - state.get("last_activity", 0) < 1800):
        return False
    # A verified session also fails closed if the mounted key disappears or
    # its Device ciphertext becomes unusable.
    decrypt_admin_secret(device.secret_ciphertext)
    return True
