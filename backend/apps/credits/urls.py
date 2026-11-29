from django.urls import path
from apps.credits.views import BalanceView, ConsumeTokenView, TopUpView

urlpatterns = [
    path("balance/", BalanceView.as_view(), name="balance"),
    path("consume-token/", ConsumeTokenView.as_view(), name="consume-token"),
    path("topup/", TopUpView.as_view(), name="topup"),
]
