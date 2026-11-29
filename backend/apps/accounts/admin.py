from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from apps.accounts.models import AppUser
from apps.credits.models import UserCredit


class CreditInline(admin.TabularInline):
    model = UserCredit
    extra = 0
    fields = ("balance",)


@admin.register(AppUser)
class AppUserAdmin(BaseUserAdmin):
    list_display = ("user_id", "is_staff", "is_active", "created_at")
    search_fields = ("user_id",)
    ordering = ("-created_at",)
    inlines = [CreditInline]
    fieldsets = (
        (None, {"fields": ("user_id", "password")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser")}),
    )
    add_fieldsets = (
        (None, {"fields": ("user_id", "password1", "password2")}),
    )
    filter_horizontal = ()
