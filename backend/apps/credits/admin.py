from django.contrib import admin
from apps.credits.models import UserCredit, CreditTransaction


@admin.register(UserCredit)
class UserCreditAdmin(admin.ModelAdmin):
    list_display = ("user", "balance", "updated_at")
    search_fields = ("user__user_id",)
    list_select_related = ("user",)


@admin.register(CreditTransaction)
class CreditTransactionAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "amount", "balance_after", "created_at")
    list_filter = ("action",)
    search_fields = ("user__user_id",)
    list_select_related = ("user",)
    readonly_fields = ("user", "action", "amount", "balance_after", "created_at")
