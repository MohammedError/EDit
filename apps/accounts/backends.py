"""Two separate ways in, decided by the page the request comes from.

- Employees and staff sign in with their email address on the employee page (/accounts/login/). The Administrator
  cannot sign in there, even with the right email and password.
- The Administrator signs in with their own username on the administrator page (/administrator/sign-in/), and on the
  low-level admin site, which is not reachable from the internet. Nobody else can sign in on those pages.

django-axes counts failures on both (it wraps authenticate()), so repeated guesses lock the username and address.
"""

from django.contrib.auth.backends import ModelBackend

ADMIN_PATHS = ("/administrator/sign-in/", "/system-admin/login/")


def admin_page(request):
    return bool(request is not None and request.path.startswith(ADMIN_PATHS))


class EmployeeBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if admin_page(request):
            return None
        user = super().authenticate(request, username=username, password=password, **kwargs)
        if user is not None and user.is_superuser:
            return None
        return user


class AdministratorBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if not admin_page(request) or not username or not password:
            return None
        from .models import User

        user = User.objects.filter(is_superuser=True, admin_username=username.strip().lower()).first()
        if user is None:
            User().set_password(password)  # same work as a real check, so timing does not tell the name exists
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
