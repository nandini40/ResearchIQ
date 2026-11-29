import re
from rest_framework import serializers

SAFE_PATTERN = re.compile(r"^[\w@.\-]{1,64}$")
HHMM_PATTERN = re.compile(r"^\d{4}$")


class AdminLoginSerializer(serializers.Serializer):
    password = serializers.CharField(max_length=4)

    def validate_password(self, value):
        if not HHMM_PATTERN.match(value):
            raise serializers.ValidationError("Invalid format.")
        return value


class UserLoginSerializer(serializers.Serializer):
    user_id = serializers.CharField(max_length=64)
    password = serializers.CharField(max_length=128)

    def validate_user_id(self, value):
        if not SAFE_PATTERN.match(value):
            raise serializers.ValidationError("Invalid characters.")
        return value

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("Too short.")
        return value


class CreateUserSerializer(serializers.Serializer):
    user_id = serializers.CharField(max_length=64)
    password = serializers.CharField(max_length=128, min_length=8)
    initial_credits = serializers.IntegerField(min_value=0, max_value=100000, default=0)

    def validate_user_id(self, value):
        if not SAFE_PATTERN.match(value):
            raise serializers.ValidationError("Invalid characters.")
        return value
