from rest_framework import serializers


class ConsumeSerializer(serializers.Serializer):
    amount = serializers.IntegerField(min_value=1, max_value=1000)


class TopUpSerializer(serializers.Serializer):
    user_id = serializers.RegexField(r"^[\w@.\-]{1,64}$")
    amount = serializers.IntegerField(min_value=1, max_value=100000)
