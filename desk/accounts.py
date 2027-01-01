import time

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView
from django.core.exceptions import ValidationError
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_POST


class StaffForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if user.is_superuser or not user.is_staff:
            raise ValidationError("Please use a staff ID here.")


class AdminForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise ValidationError("This login is only for the admin.")


class StaffLogin(LoginView):
    authentication_form = StaffForm


class AdminLogin(LoginView):
    authentication_form = AdminForm
    extra_context = {"admin_mode": True}

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get("admin_unlocked"):
            return redirect("login")
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse("panel")


@require_POST
def admin_code(request):
    session = request.session
    if time.time() < session.get("locked_until", 0):
        messages.error(request, "Too many tries. Wait 5 minutes.")
    elif request.POST.get("code") == settings.ADMIN_CODE:
        session["admin_unlocked"] = True
        session["tries"] = 0
        return redirect("admin_login")
    else:
        session["tries"] = session.get("tries", 0) + 1
        if session["tries"] >= 5:
            session["locked_until"] = time.time() + 300
            session["tries"] = 0
        messages.error(request, "Wrong admin code.")
    return redirect("login")
