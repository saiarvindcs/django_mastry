import time
from django.http import JsonResponse


class RequestTimingAndBlockMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # --- BEFORE VIEW ---
        if request.headers.get("X-Block-Me", "").lower() == "true":
            return JsonResponse(
                {"error": "Blocked at middleware layer before reaching view"},
                status=403,
            )

        start_time = time.perf_counter()

        # Pass request down to next middleware / view
        response = self.get_response(request)

        # --- AFTER VIEW ---
        duration_ms = (time.perf_counter() - start_time) * 1000
        response["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        return response