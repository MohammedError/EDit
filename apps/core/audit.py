from .models import AuditLog


def client_ip(request):
    if request is None:
        return None
    # REMOTE_ADDR only: X-Forwarded-For is spoofable unless the proxy is trusted and configured.
    return request.META.get("REMOTE_ADDR") or None


def record(action, *, request=None, actor=None, target=None, details=None):
    if actor is None and request is not None and request.user.is_authenticated:
        actor = request.user
    return AuditLog.objects.create(
        actor=actor,
        actor_label=getattr(actor, "email", "") or ("system" if actor is None else str(actor)),
        action=action,
        target_type=target._meta.label if target is not None else "",
        target_id=str(target.pk) if target is not None else "",
        target_label=str(getattr(target, "audit_label", None) or target)[:255] if target is not None else "",
        details=details or {},
        ip_address=client_ip(request),
    )
