from datetime import timezone as dt_timezone

from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .jwt_service import generate_access_token, generate_refresh_token, decode_token
from .models import User, RefreshToken
from .serializers import RegisterSerializer, LoginSerializer


class PingView(APIView):
    def get(self, request):
        return Response({"status": "ok"})


class RegisterView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({"id": user.id, "email": user.email}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        ...

        try:
            user = User.objects.get(email=data["email"])
        except User.DoesNotExist:
            return Response({"detail": "Неверные учетные данные"}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.check_password(data["password"]):
            return Response({"detail": "Неверные учетные данные"}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.is_active:
            return Response({"detail": "Пользователь деактивирован"}, status=status.HTTP_401_UNAUTHORIZED)

        access = generate_access_token(user.id)
        refresh, jti, exp_ts = generate_refresh_token(user.id)

        expires_at = timezone.datetime.fromtimestamp(exp_ts, tz=dt_timezone.utc)
        RefreshToken.objects.create(user=user, jti=jti, expires_at=expires_at)

        return Response({"access": access, "refresh": refresh})


class RefreshView(APIView):
    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self, request):
        token = request.data.get("refresh")
        if not token:
            return Response({"detail": "Refresh token required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            payload = decode_token(token)
        except Exception:
            return Response({"detail": "Invalid refresh token"}, status=status.HTTP_401_UNAUTHORIZED)

        if payload.get("type") != "refresh":
            return Response({"detail": "Invalid token type"}, status=status.HTTP_401_UNAUTHORIZED)

        jti = payload.get("jti")
        user_id = payload.get("sub")
        try:
            rt = RefreshToken.objects.get(jti=jti, user_id=user_id, revoked=False)
        except RefreshToken.DoesNotExist:
            return Response({"detail": "Refresh token revoked or not found"}, status=status.HTTP_401_UNAUTHORIZED)

        rt.revoke()

        access = generate_access_token(user_id)
        new_refresh, new_jti, new_exp = generate_refresh_token(user_id)
        expires_at = timezone.datetime.fromtimestamp(new_exp, tz=dt_timezone.utc)
        RefreshToken.objects.create(user_id=user_id, jti=new_jti, expires_at=expires_at)

        return Response({"access": access, "refresh": new_refresh})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self, request):
        jti = request.data.get("jti")
        if not jti:
            token = request.data.get("refresh")
            if token:
                try:
                    payload = decode_token(token)
                    jti = payload.get("jti")
                except Exception:
                    pass

        if jti:
            RefreshToken.objects.filter(jti=jti, user=request.user).update(revoked=True)
            return Response({"detail": "Logged out"}, status=status.HTTP_200_OK)

        return Response({"detail": "No refresh token specified"}, status=status.HTTP_400_BAD_REQUEST)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "patronymic": user.patronymic,
            "is_active": user.is_active,
        })


class DeactivateView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(request_body=RegisterSerializer)
    def post(self, request):
        user = request.user
        user.is_active = False
        user.save(update_fields=["is_active"])
        user.refresh_tokens.filter(revoked=False).update(revoked=True)
        return Response({"detail": "Account deactivated"}, status=status.HTTP_200_OK)
