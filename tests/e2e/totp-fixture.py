"""Private stdin/stdout pipe for the established library's synthetic browser TOTP."""
import base64
import sys
from django_otp.oath import totp

secret = base64.b32decode(sys.stdin.read().strip())
sys.stdout.write(f"{totp(secret):06d}")
