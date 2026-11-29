import redis as redis_lib
from django.conf import settings
from urllib.parse import urlparse

_url = urlparse(settings.REDIS_URL)
redis_client = redis_lib.Redis(
    host=_url.hostname,
    port=_url.port or 6379,
    db=int(_url.path.lstrip("/") or 0),
    decode_responses=True,
    socket_connect_timeout=5,
)
