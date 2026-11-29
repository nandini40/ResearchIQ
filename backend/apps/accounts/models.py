from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class AppUserManager(BaseUserManager):
    def create_user(self, user_id, password=None, **extra):
        if not user_id:
            raise ValueError("user_id required")
        user = self.model(user_id=user_id, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, user_id, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(user_id, password, **extra)


class AppUser(AbstractBaseUser, PermissionsMixin):
    user_id = models.CharField(max_length=64, unique=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "user_id"
    objects = AppUserManager()

    class Meta:
        db_table = "app_users"

    def __str__(self):
        return self.user_id
