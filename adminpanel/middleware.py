from django.shortcuts import redirect
from django.urls import reverse

class AdminLoginRequiredMiddleware:
    """
    Protects all adminpanel URLs.
    Allows access only if admin_id exists in session.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        admin_paths = [
            "/adminpanel/"
        ]

        # Allow login & register pages
        allowed_paths = [
            reverse("admin_login"),
            reverse("admin_register"),
        ]

        # Check only adminpanel URLs
        if request.path.startswith("/adminpanel/"):

            # Allow whitelisted paths
            if request.path in allowed_paths:
                return self.get_response(request)

            # 🔐 Check admin session
            if not request.session.get("admin_id"):
                return redirect("admin_login")

        return self.get_response(request)
