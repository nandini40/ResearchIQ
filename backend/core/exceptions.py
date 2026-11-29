import logging
import rest_framework.views as drf_views
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = drf_views.exception_handler(exc, context)
    if response is not None:
        error_msg = (
            response.data.get("detail", str(exc))
            if isinstance(response.data, dict)
            else str(exc)
        )
        return Response({"error": str(error_msg)}, status=response.status_code)
    logger.exception("Unhandled exception: %s", exc)
    return Response(
        {"error": "An unexpected error occurred."},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
