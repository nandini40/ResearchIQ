from django.urls import path
from apps.accounts.views import AdminLoginView, UserLoginView, AdminUsersView

urlpatterns = [
    path("admin-login/", AdminLoginView.as_view(), name="admin-login"),
    path("login/", UserLoginView.as_view(), name="user-login"),
    path("users/", AdminUsersView.as_view(), name="admin-users"),
]
