"""Fail before getpass's fallback can read a secret with terminal echo enabled."""
import getpass
import warnings

from django.views.decorators.debug import sensitive_variables


@sensitive_variables()
def hidden_input(prompt):
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass(prompt)
        except (getpass.GetPassWarning, EOFError):
            raise ValueError("A terminal supporting hidden secret input is required.") from None
