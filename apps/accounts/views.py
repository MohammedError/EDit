from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext_lazy as _

from apps.core import audit
from apps.core.audit import client_ip

from . import magic_link
from .tasks import request_sign_in_link


class EmailForm(forms.Form):
    email = forms.EmailField(label=_("Work email"), max_length=254)


def _safe_next(request, value):
    if value and url_has_allowed_host_and_scheme(value, {request.get_host()}, require_https=request.is_secure()):
        return value
    return ""


def _links_retired():
    """The Academy signs people in with their password only. Sign-in links belong to the earlier portal and are not
    offered while it is off: their pages lead to the sign-in page."""
    from django.conf import settings

    return not settings.LEGACY_EMPLOYEE_PORTAL


def sign_in(request):
    if _links_retired():
        return redirect("login")
    if request.user.is_authenticated:
        return redirect("home")
    form = EmailForm(request.POST or None)
    next_url = _safe_next(request, request.POST.get("next") or request.GET.get("next", ""))
    if request.method == "POST" and form.is_valid():
        request_sign_in_link.delay(form.cleaned_data["email"], client_ip(request) or "", next_url)
        request.session["sign_in_email"] = form.cleaned_data["email"]
        return redirect("sign_in_sent")
    return render(request, "accounts/sign_in.html", {"form": form, "next": next_url})


def sign_in_sent(request):
    if _links_retired():
        return redirect("login")
    return render(request, "accounts/sign_in_sent.html", {"email": request.session.get("sign_in_email", "")})


def magic_link_view(request, token):
    if _links_retired():
        return redirect("login")
    if request.method == "GET":
        # Never consume on GET: mail security scanners pre-open links.
        return render(request, "accounts/magic_link.html", {"valid": magic_link.token_is_valid(token)})
    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])
    user, next_url = magic_link.consume(token)
    if user is None:
        return render(request, "accounts/magic_link.html", {"valid": False}, status=400)
    login(request, user, backend="apps.accounts.backends.EmployeeBackend")
    audit.record("auth.magic_link_login", request=request, actor=user)
    return redirect(_safe_next(request, next_url) or "home")


@login_required
def account(request):
    """The few things that are a person's own to set: language (pages and email) and, on this device, less motion."""
    from apps.core.views import set_language
    from apps.courses.learning import employee_for
    from apps.courses.models import CourseCertificate
    from apps.courses.strings import strings
    from apps.courses.views import page_language

    employee = employee_for(request.user)
    if request.method == "POST":
        language = request.POST.get("language")
        if language in dict(settings.LANGUAGES):
            if employee and employee.preferred_language != language:
                employee.preferred_language = language
                employee.save(update_fields=["preferred_language"])
            messages.success(request, strings(language)["account_saved"])
        return set_language(request)
    certificates = CourseCertificate.objects.filter(enrollment__employee=employee, status="valid").select_related("enrollment") if employee else []
    return render(request, "accounts/account.html", {"t": strings(page_language()), "ui_language": page_language(), "employee": employee, "certificates": certificates})


# ---- Creating an account (anyone, with an address they own) -----------------------------------------------------------

class SignUpForm(forms.Form):
    """Only these fields are read: nothing in a request can ask for a role, staff rights or the Administrator."""

    full_name = forms.CharField(max_length=200)
    email = forms.EmailField(max_length=254)
    password = forms.CharField(max_length=128, strip=False)
    # The page has one password field with a show button; a second field is checked only when a client still sends one
    password_again = forms.CharField(max_length=128, strip=False, required=False)
    language = forms.ChoiceField(choices=[("ar", "ar"), ("en", "en")], required=False)


def sign_up(request):
    """The same answer for every address that is not refused on the spot (a weak password or a typo): the page never
    says whether an address is on the company list or already has an account."""
    from . import registration

    if request.user.is_authenticated:
        return redirect("home")
    form = SignUpForm(request.POST or None)
    problems = []
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        if data["password_again"] and data["password"] != data["password_again"]:
            problems = ["mismatch"]
        else:
            outcome, password_problems = registration.register(
                data["email"], data["password"], data["language"] or request.LANGUAGE_CODE[:2], ip=client_ip(request) or "",
                full_name=data["full_name"])
            if outcome == registration.Outcome.INVALID:
                problems = password_problems or ["weak"]
            else:
                request.session["sign_up_email"] = data["email"].strip().lower()
                return redirect("sign_up_sent")
    elif request.method == "POST":
        problems = ["form"]
    return render(request, "accounts/sign_up.html", {"form": form, "problems": problems}, status=400 if problems else 200)


def sign_up_sent(request):
    """Where the code from the confirmation email is typed. Right after signing up the address is known from the session;
    someone who comes back later (from the sign in page) types it with the code."""
    from . import registration
    from .tasks import send_account_ready

    email = request.session.get("sign_up_email", "")
    typed = (request.POST.get("email") or "").strip().lower()[:254] if not email else ""
    resent, wrong = None, ""
    if request.method == "POST":
        ip = client_ip(request) or ""
        if request.POST.get("action") == "resend":
            if email or typed:
                resent = registration.resend(email or typed, ip=ip)
        else:
            user, state = registration.confirm_code(email or typed, request.POST.get("code"), ip=ip)
            if user is not None:
                request.session.pop("sign_up_email", None)
                login(request, user, backend="apps.accounts.backends.EmployeeBackend")
                send_account_ready.delay(user.pk)
                return redirect("learn:home")
            wrong = state
    return render(request, "accounts/sign_up_sent.html", {
        "email": email, "typed_email": typed, "resent": resent, "limited": resent == registration.Outcome.LIMITED,
        "wrong": wrong, "pending": bool(request.GET.get("pending")) and bool(email)}, status=400 if wrong else 200)


class SignInView(auth_views.LoginView):
    """The employee sign in page. The right address and password of an account still waiting for its code lead to the
    code page instead of a generic refusal (people otherwise think the password is wrong)."""

    redirect_authenticated_user = True

    def form_invalid(self, form):
        from . import registration

        email = (form.data.get("username") or "").strip().lower()[:254]
        if registration.awaiting(email, form.data.get("password") or ""):
            self.request.session["sign_up_email"] = email
            return redirect(reverse("sign_up_sent") + "?pending=1")
        return super().form_invalid(form)


def verify_email(request, token):
    """Opening the link shows a button; only pressing it activates the account (mail scanners open links)."""
    from . import registration
    from .tasks import send_account_ready

    if request.method == "GET":
        return render(request, "accounts/verify_email.html", {"state": registration.check(token)})
    if request.method != "POST":
        return HttpResponseNotAllowed(["GET", "POST"])
    user, state = registration.confirm(token, ip=client_ip(request) or "")
    if user is None:
        return render(request, "accounts/verify_email.html", {"state": state}, status=400)
    login(request, user, backend="apps.accounts.backends.EmployeeBackend")
    send_account_ready.delay(user.pk)
    return redirect("learn:home")


# ---- Choosing a new password ------------------------------------------------------------------------------------

def password_reset(request):
    """The same answer for every address: the page never says whether it has an account."""
    from . import recovery

    form = EmailForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        recovery.request(form.cleaned_data["email"], ip=client_ip(request) or "")
        request.session["reset_email"] = form.cleaned_data["email"].strip().lower()
        return redirect("password_reset_sent")
    return render(request, "accounts/password_reset.html", {"form": form, "problem": request.method == "POST"},
                  status=400 if request.method == "POST" else 200)


def password_reset_sent(request):
    """Where the code from the reset email is typed with the new password."""
    from . import recovery
    from .tasks import send_password_changed

    email = request.session.get("reset_email", "")
    typed = (request.POST.get("email") or "").strip().lower()[:254] if not email else ""
    wrong, problems = "", []
    if request.method == "POST":
        user, wrong, problems = recovery.reset_with_code(
            email or typed, request.POST.get("code"), request.POST.get("password", ""), request.POST.get("password_again"),
            ip=client_ip(request) or "")
        if user is not None:
            request.session.pop("reset_email", None)
            send_password_changed.delay(user.pk)
            return redirect(f"{reverse('login')}?reset=1")
    return render(request, "accounts/password_reset_sent.html", {
        "email": email, "typed_email": typed, "wrong": wrong, "problems": problems},
        status=400 if wrong or problems else 200)


def password_reset_confirm(request, uidb64, token):
    """Opening the link shows the form; only a new password that passes the checks uses it up."""
    from . import recovery
    from .tasks import send_password_changed

    user = recovery.user_for(uidb64, token, ip=client_ip(request) or "")
    if user is None:
        return render(request, "accounts/password_reset_confirm.html", {"valid": False}, status=400)
    problems = []
    if request.method == "POST":
        problems = recovery.set_password(user, request.POST.get("password", ""), request.POST.get("password_again"))
        if not problems:
            send_password_changed.delay(user.pk)
            return redirect(f"{reverse('login')}?reset=1")
    return render(request, "accounts/password_reset_confirm.html", {"valid": True, "problems": problems},
                  status=400 if problems else 200)
