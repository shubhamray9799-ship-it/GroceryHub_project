from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import logout


class UserLoginRequiredMiddleware:
    """
    Protects user pages.
    Allows access only if user is logged in.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        
        #AUTO LOGOUT (ONLY NORMAL USERS)
        if request.user.is_authenticated and not request.user.is_staff:

            last_activity = request.session.get("last_activity")
            now = timezone.now().timestamp()

            if last_activity:
                # 30 minutes = 1800 seconds
                if now - last_activity > 1800:
                    logout(request)
                    request.session.flush()
                    return redirect("login")

            # update activity time
            request.session["last_activity"] = now


        # URLs that REQUIRE user login
        # /url path/
        protected_paths = [
            "/cart/",
            "/checkout/",
            "/home/my-orders/",
            "/profile/",
            "/cart/ajax/",   # 👈 THIS IS THE KEY
            "/products/"
            

        ]

        # URLs allowed without login
        allowed_paths = [
            reverse("login"),
            reverse("register"),
            
        ]

        # Skip admin area
        if request.path.startswith("/adminpanel/"):
            return self.get_response(request)

        # Protect user URLs
        if any(request.path.startswith(p) for p in protected_paths):
            if not request.user.is_authenticated:
                return redirect("login")

        return self.get_response(request)
