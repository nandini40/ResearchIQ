import re
from rest_framework import serializers

INJECTION_PATTERN = re.compile(r"(<[^>]+>|;\s*--|'\s*OR\s+|--\s*$)", re.IGNORECASE)


class AskSerializer(serializers.Serializer):
    paper_id = serializers.IntegerField(min_value=1)
    question = serializers.CharField(min_length=3, max_length=500)

    def validate_question(self, value):
        cleaned = value.strip()
        if INJECTION_PATTERN.search(cleaned):
            raise serializers.ValidationError("Invalid characters.")
        return cleaned


class SummarizeSerializer(serializers.Serializer):
    paper_id = serializers.IntegerField(min_value=1)
