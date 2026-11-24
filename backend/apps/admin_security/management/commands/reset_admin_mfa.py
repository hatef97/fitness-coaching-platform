from apps.admin_security.management.recovery_command import ControlledResetCommand
from apps.admin_security.recovery import reset_mfa


class Command(ControlledResetCommand):
    help = "Reset Administrator MFA through explicit operator authority and a new private enrollment grant."
    action = "RESET_ADMIN_MFA"
    reset = staticmethod(reset_mfa)
    success_note = "MFA reset; old factors/sessions invalid. Read only the new private enrollment grant."

    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument("--grant-output", required=True, help="New private file, never overwritten.")

    def read_change(self, options):
        return {"output_path": options["grant_output"]}
