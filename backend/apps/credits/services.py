import logging
from django.db import transaction
from apps.credits.models import UserCredit, CreditTransaction
from core.redis_client import redis_client

logger = logging.getLogger(__name__)
CREDIT_CACHE_TTL = 300


def credit_cache_key(user_id: str) -> str:
    return f"credits:{user_id}"


def get_cached_balance(user_id: str):
    val = redis_client.get(credit_cache_key(user_id))
    return int(val) if val is not None else None


def set_cached_balance(user_id: str, balance: int) -> None:
    redis_client.set(credit_cache_key(user_id), balance, ex=CREDIT_CACHE_TTL)


class InsufficientCreditsError(Exception):
    pass


def atomic_consume(user, amount: int) -> int:
    uid = user.user_id
    lock_key = f"lock:credits:{uid}"
    with redis_client.lock(lock_key, timeout=5, blocking_timeout=3):
        with transaction.atomic():
            credit, _ = UserCredit.objects.select_for_update().get_or_create(
                user=user, defaults={"balance": 0}
            )
            if credit.balance < amount:
                raise InsufficientCreditsError("Insufficient credits.")
            credit.balance -= amount
            credit.save(update_fields=["balance", "updated_at"])
            CreditTransaction.objects.create(
                user=user,
                action=CreditTransaction.ACTION_CONSUME,
                amount=amount,
                balance_after=credit.balance,
            )
            set_cached_balance(uid, credit.balance)
            logger.info("Credits consumed: user=%s amount=%d balance=%d", uid, amount, credit.balance)
            return credit.balance
