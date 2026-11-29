from django.contrib import admin
from apps.papers.models import PaperDocument


@admin.register(PaperDocument)
class PaperDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "num_pages", "created_at")
    search_fields = ("title", "user__user_id")
    list_select_related = ("user",)
