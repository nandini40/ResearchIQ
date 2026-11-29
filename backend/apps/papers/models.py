from django.db import models
from django.conf import settings


class PaperDocument(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="papers",
    )
    title = models.CharField(max_length=255)
    num_pages = models.PositiveIntegerField(default=1)
    chunks = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "paper_documents"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.user.user_id})"
