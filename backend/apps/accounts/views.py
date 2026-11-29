import hmac
import logging
from datetime import datetime

import pytz
from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import AppUser
from apps.accounts.serializers import (
    AdminLoginSerializer,
    UserLoginSerializer,
    CreateUserSerializer,
)
from apps.credits.models import UserCredit, CreditTransaction
from core.redis_client import redis_client

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5
BASE_LOCKOUT = 30


def _rate_key(prefix: str, identifier: str) -> str:
    return f"ratelimit:{prefix}:{identifier}"


def _check_lockout(key: str) -> tuple[bool, int]:
    attempts = int(redis_client.get(key) or 0)
    if attempts >= MAX_ATTEMPTS:
        ttl = redis_client.ttl(key)
        return True, max(ttl, 0)
    return False, 0


def _record_failure(key: str, attempts: int) -> None:
    lockout_duration = BASE_LOCKOUT * (2 ** max(attempts - MAX_ATTEMPTS + 1, 0))
    redis_client.set(key, attempts + 1, ex=min(lockout_duration, 3600))


def _clear_rate(key: str) -> None:
    redis_client.delete(key)


def _current_hhmm() -> str:
    tz = pytz.timezone(getattr(settings, "ADMIN_TZ", "UTC"))
    return datetime.now(tz).strftime("%H%M")


class AdminLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = AdminLoginSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "Invalid password format."}, status=status.HTTP_400_BAD_REQUEST)

        ip = request.META.get("HTTP_X_FORWARDED_FOR", request.META.get("REMOTE_ADDR", "unknown"))
        rkey = _rate_key("admin", ip)
        locked, wait = _check_lockout(rkey)
        if locked:
            return Response({"error": f"Too many attempts. Retry in {wait}s."}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        password = ser.validated_data["password"]
        expected = _current_hhmm()

        if not hmac.compare_digest(password.encode(), expected.encode()):
            attempts = int(redis_client.get(rkey) or 0)
            _record_failure(rkey, attempts)
            logger.warning("Admin login failed from %s", ip)
            return Response({"error": "Invalid password."}, status=status.HTTP_401_UNAUTHORIZED)

        _clear_rate(rkey)
        admin = AppUser.objects.filter(is_staff=True).first()
        if not admin:
            return Response({"error": "No admin user configured."}, status=status.HTTP_404_NOT_FOUND)

        refresh = RefreshToken.for_user(admin)
        refresh["is_admin"] = True
        logger.info("Admin login success from %s", ip)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user_id": admin.user_id,
            "is_admin": True,
        })


class UserLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        ser = UserLoginSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "Invalid credentials format."}, status=status.HTTP_400_BAD_REQUEST)

        user_id = ser.validated_data["user_id"]
        password = ser.validated_data["password"]
        ip = request.META.get("HTTP_X_FORWARDED_FOR", request.META.get("REMOTE_ADDR", "unknown"))
        rkey = _rate_key("user", f"{ip}:{user_id}")

        locked, wait = _check_lockout(rkey)
        if locked:
            return Response({"error": f"Too many attempts. Retry in {wait}s."}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        try:
            user = AppUser.objects.get(user_id=user_id)
        except AppUser.DoesNotExist:
            attempts = int(redis_client.get(rkey) or 0)
            _record_failure(rkey, attempts)
            return Response({"error": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.check_password(password) or not user.is_active:
            attempts = int(redis_client.get(rkey) or 0)
            _record_failure(rkey, attempts)
            logger.warning("User login failed: %s from %s", user_id, ip)
            return Response({"error": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED)

        _clear_rate(rkey)
        refresh = RefreshToken.for_user(user)
        logger.info("User login: %s from %s", user_id, ip)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user_id": user.user_id,
            "is_admin": user.is_staff,
        })


class AdminUsersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        users = AppUser.objects.select_related("credit").order_by("-created_at")
        data = [
            {
                "user_id": u.user_id,
                "is_staff": u.is_staff,
                "is_active": u.is_active,
                "balance": u.credit.balance if hasattr(u, "credit") else 0,
            }
            for u in users
        ]
        return Response({"users": data})

    def post(self, request):
        ser = CreateUserSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "Invalid user input."}, status=status.HTTP_400_BAD_REQUEST)

        uid = ser.validated_data["user_id"]
        if AppUser.objects.filter(user_id=uid).exists():
            return Response({"error": "User already exists."}, status=status.HTTP_409_CONFLICT)

        user = AppUser.objects.create_user(
            user_id=uid,
            password=ser.validated_data["password"],
        )
        initial = ser.validated_data["initial_credits"]
        UserCredit.objects.create(user=user, balance=initial)
        if initial > 0:
            CreditTransaction.objects.create(
                user=user,
                action=CreditTransaction.ACTION_TOPUP,
                amount=initial,
                balance_after=initial,
            )
        redis_client.set(f"credits:{uid}", initial, ex=300)
        logger.info("Admin %s created user %s with %d credits", request.user.user_id, uid, initial)
        return Response({"user_id": uid, "balance": initial}, status=status.HTTP_201_CREATED)
