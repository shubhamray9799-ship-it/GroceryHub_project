from django.shortcuts import redirect

def admin_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.session.get("admin_id"):
            return view_func(request, *args, **kwargs)
        return redirect("admin_login")  # login page
    return wrapper
