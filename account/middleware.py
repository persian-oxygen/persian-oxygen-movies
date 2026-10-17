
from django.utils import timezone

from .models import DeviceSession


class DeviceSessionMiddleware:
    """
    Track the authenticated user's current Django session.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        user = getattr(request, "user", None)
        session_key = request.session.session_key

        if (
            user is not None
            and user.is_authenticated
            and session_key
        ):
            ip_address = request.META.get("REMOTE_ADDR")
            user_agent = request.META.get("HTTP_USER_AGENT", "")

            DeviceSession.objects.update_or_create(
                session_key=session_key,
                defaults={
                    "user": user,
                    "last_activity": timezone.now(),
                    "ip_address": ip_address or None,
                    "user_agent": user_agent[:2000],
                },
            )

        return response


        