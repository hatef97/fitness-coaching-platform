from django.views.decorators.debug import sensitive_variables

from apps.admin_security.management.recovery_command import ControlledResetCommand
from apps.admin_security.recovery import reset_password
from shared.hidden_input import hidden_input


class Command(ControlledResetCommand):
    help = "Reset an Administrator password through explicitly authorized operators; hidden inputs only."
    action = "RESET_ADMIN_PASSWORD"
    reset = staticmethod(reset_password)
    success_note = "password reset; previous Administrator sessions are invalid."

    @sensitive_variables()
    def read_change(self, options):
        password = hidden_input("New Administrator password: ")
        if password != hidden_input("Repeat Administrator password: "):
            raise ValueError("Passwords do not match.")
        return {"password": password}
