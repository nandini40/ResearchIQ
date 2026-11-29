from django.db import models
from django.conf import settings


class UserCredit(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="credit",
    )
    balance = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_credits"

    def __str__(self):
        return f"{self.user.user_id}: {self.balance}"


class CreditTransaction(models.Model):
    ACTION_CONSUME = "consume"
    ACTION_TOPUP = "topup"
    ACTIONS = [(ACTION_CONSUME, "Consume"), (ACTION_TOPUP, "Top-up")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    action = models.CharField(max_length=10, choices=ACTIONS)
    amount = models.IntegerField()
    balance_after = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "credit_transactions"
        ordering = ["-created_at"]
