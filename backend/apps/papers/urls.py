from django.urls import path
from apps.papers.views import PaperListView, PaperUploadView, PaperAskView, PaperSummarizeView

urlpatterns = [
    path("", PaperListView.as_view(), name="paper-list"),
    path("upload/", PaperUploadView.as_view(), name="paper-upload"),
    path("ask/", PaperAskView.as_view(), name="paper-ask"),
    path("summarize/", PaperSummarizeView.as_view(), name="paper-summarize"),
]
