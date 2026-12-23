"""The one Administrator, protected below every interface.

- User.save refuses a second superuser (apps/accounts/models.py).
- The full role (the "system_admin" group, every permission) can only belong to that superuser: adding it to anyone
  else raises, whether from a form, the admin site, a script or the import.
- The low-level admin site opens only for the superuser.
"""

from django.core.exceptions import PermissionDenied, ValidationError

from .roles import SYSTEM_ADMIN


def only_the_administrator(request):
    user = request.user
    return bool(user.is_authenticated and user.is_active and user.is_superuser)


def keep_full_role_for_administrator(sender, instance, action, pk_set, model, reverse, **kwargs):
    if action != "pre_add" or not pk_set:
        return
    from django.contrib.auth.models import Group

    from .models import User

    if not reverse:  # user.groups.add(group)
        if not instance.is_superuser and Group.objects.filter(pk__in=pk_set, name=SYSTEM_ADMIN).exists():
            raise ValidationError("The full role belongs to the Administrator only.")
    elif instance.name == SYSTEM_ADMIN:  # group.user_set.add(user)
        if User.objects.filter(pk__in=pk_set, is_superuser=False).exists():
            raise ValidationError("The full role belongs to the Administrator only.")


__all__ = ["only_the_administrator", "keep_full_role_for_administrator", "PermissionDenied"]
