import secrets

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .stats import all_stats
from .models import Activity, StaffProfile

admin_only = user_passes_test(lambda u: u.is_superuser, login_url="login")


class StaffDetailForm(forms.Form):
    name = forms.CharField(label="Full name", max_length=100)
    phone = forms.RegexField(label="Mobile number", regex=r"^[0-9]{10}$",
                             error_messages={"invalid": "Enter 10 digits."})
    email = forms.EmailField()
    password = forms.CharField(
        label="Password", required=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}))

    def clean_password(self):
        value = self.cleaned_data["password"]
        if value:
            validate_password(value)
        return value


def new_password():
    letters = "ABCDEFGHJKMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789"
    return "".join(secrets.choice(letters) for _ in range(10))


@admin_only
def panel(request):
    form = StaffDetailForm(request.POST or None)
    if form.is_valid():
        data = form.cleaned_data
        password = data["password"] or new_password()
        with transaction.atomic():
            user = User.objects.create_user(
                username="new-" + secrets.token_hex(6), password=password,
                first_name=data["name"], email=data["email"], is_staff=True)
            user.username = f"VA{user.pk:03d}"
            user.save()
            StaffProfile.objects.create(user=user, phone=data["phone"])
        request.session["new_login"] = {"id": user.username, "password": password}
        return redirect("panel")

    staff = User.objects.filter(is_staff=True, is_superuser=False).select_related("staffprofile").order_by("pk")
    logs = Activity.objects.select_related("user", "ticket").order_by("-at")
    selected = request.GET.get("staff", "")
    if selected.isdigit():
        logs = logs.filter(user_id=selected)
    cards = [("Total staff", staff.count()),
             ("Active staff", staff.filter(is_active=True).count()),
             ("Replies today", Activity.objects.filter(action="Reply", at__date=timezone.localdate()).count())]
    detail, edit_form = None, None
    chosen = request.GET.get("detail", "")
    if chosen.isdigit():
        detail = staff.filter(pk=chosen).first()
    if detail:
        profile = StaffProfile.objects.filter(user=detail).first()
        edit_form = StaffDetailForm(auto_id="edit_%s", initial={
            "name": detail.first_name, "email": detail.email,
            "phone": profile.phone if profile else ""})
    return render(request, "desk/panel.html",
                  {"form": form, "staff": staff, "logs": logs[:100], "cards": cards,
                   "new_login": request.session.pop("new_login", None), "board": all_stats(),
                   "detail": detail, "edit_form": edit_form})


@admin_only
@require_POST
def toggle_staff(request, pk):
    user = get_object_or_404(User, pk=pk, is_superuser=False, is_staff=True)
    if request.POST.get("action") == "update":
        form = StaffDetailForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            user.first_name, user.email = data["name"], data["email"]
            if data["password"]:
                user.set_password(data["password"])
                request.session["new_login"] = {"id": user.username, "password": data["password"]}
            user.save()
            StaffProfile.objects.update_or_create(user=user, defaults={"phone": data["phone"]})
            messages.success(request, f"{user.username} detail saved.")
        else:
            for field, errors in form.errors.items():
                messages.error(request, f"{field}: {' '.join(errors)}")
        return redirect(f"{reverse('panel')}?detail={user.pk}#detail")
    if request.POST.get("action") == "reset":
        password = new_password()
        user.set_password(password)
        user.save()
        request.session["new_login"] = {"id": user.username, "password": password}
    else:
        user.is_active = not user.is_active
        user.save()
        messages.success(request, f"{user.username} updated.")
    return redirect("panel")
