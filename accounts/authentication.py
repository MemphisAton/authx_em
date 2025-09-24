from rest_framework import authentication
from rest_framework import exceptions

from .jwt_service import decode_token
from .models import User


class JWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        header = authentication.get_authorization_header(request).split()
        if not header or header[0].lower() != b"bearer":
            return None

        if len(header) == 1:
            raise exceptions.AuthenticationFailed("Invalid Authorization header. No credentials provided.")
        if len(header) > 2:
            raise exceptions.AuthenticationFailed(
                "Invalid Authorization header. Token string should not contain spaces.")

        token = header[1].decode()
        try:
            payload = decode_token(token)
        except Exception:
            raise exceptions.AuthenticationFailed("Invalid or expired token")

        if payload.get("type") != "access":
            raise exceptions.AuthenticationFailed("Invalid token type")

        user_id = payload.get("sub")
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed("User not found")

        if not user.is_active:
            raise exceptions.AuthenticationFailed("User is deactivated")

        return (user, None)
