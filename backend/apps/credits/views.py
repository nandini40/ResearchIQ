import logging
from django.db import transaction
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.credits.models import UserCredit, CreditTransaction
from apps.credits.serializers import ConsumeSerializer, TopUpSerializer
from apps.credits.services import (
    InsufficientCreditsError,
    atomic_consume,
    get_cached_balance,
    set_cached_balance,
)
from apps.accounts.models import AppUser
from core.redis_client import redis_client

logger = logging.getLogger(__name__)


class BalanceView(APIView):
    def get(self, request):
        uid = request.user.user_id
        cached = get_cached_balance(uid)
        if cached is not None:
            return Response({"user_id": uid, "balance": cached, "source": "cache"})
        try:
            credit = UserCredit.objects.get(user=request.user)
            set_cached_balance(uid, credit.balance)
            return Response({"user_id": uid, "balance": credit.balance, "source": "db"})
        except UserCredit.DoesNotExist:
            return Response({"user_id": uid, "balance": 0, "source": "db"})


class ConsumeTokenView(APIView):
    def post(self, request):
        ser = ConsumeSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "Invalid amount."}, status=status.HTTP_400_BAD_REQUEST)
        amount = ser.validated_data["amount"]
        try:
            new_balance = atomic_consume(request.user, amount)
            return Response({"balance": new_balance, "consumed": amount})
        except InsufficientCreditsError as e:
            return Response({"error": str(e)}, status=status.HTTP_402_PAYMENT_REQUIRED)
        except Exception:
            logger.exception("Consume error for user %s", request.user.user_id)
            return Response({"error": "Transaction failed."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TopUpView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        ser = TopUpSerializer(data=request.data)
        if not ser.is_valid():
            return Response({"error": "Invalid top-up input."}, status=status.HTTP_400_BAD_REQUEST)

        target_id = ser.validated_data["user_id"]
        amount = ser.validated_data["amount"]

        try:
            user = AppUser.objects.get(user_id=target_id)
        except AppUser.DoesNotExist:
            return Response({"error": "User not found."}, status=status.HTTP_404_NOT_FOUND)

        lock_key = f"lock:credits:{target_id}"
        with redis_client.lock(lock_key, timeout=5, blocking_timeout=3):
            with transaction.atomic():
                credit, _ = UserCredit.objects.select_for_update().get_or_create(
                    user=user, defaults={"balance": 0}
                )
                credit.balance += amount
                credit.save(update_fields=["balance", "updated_at"])
                CreditTransaction.objects.create(
                    user=user,
                    action=CreditTransaction.ACTION_TOPUP,
                    amount=amount,
                    balance_after=credit.balance,
                )
                set_cached_balance(target_id, credit.balance)
                logger.info(
                    "Top-up: user=%s amount=%d balance=%d by admin=%s",
                    target_id, amount, credit.balance, request.user.user_id,
                )
                return Response({"user_id": target_id, "balance": credit.balance, "topped_up": amount})
