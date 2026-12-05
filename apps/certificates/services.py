from django.db import transaction
from django.utils import timezone

from apps.core import audit

from .models import Certificate, CertificateEvent


def holder_name_for(user):
    employee = getattr(user, "employee", None)
    return (employee.full_name if employee else "") or user.full_name or user.email


@transaction.atomic
def issue_for_attempt(attempt, actor=None):
    """Issue the certificate for a passed attempt. Idempotent: returns the existing valid certificate."""
    existing = Certificate.objects.select_for_update().filter(
        user=attempt.user, program=attempt.program, status=Certificate.Status.VALID
    ).first()
    if existing:
        return existing, False
    if not attempt.passed:
        raise ValueError("Attempt did not pass")
    program = attempt.program
    cert = Certificate.objects.create(
        user=attempt.user, program=program, attempt=attempt, holder_name=holder_name_for(attempt.user),
        program_title_ar=program.title_ar, program_title_en=program.title_en,
        score=attempt.score, completed_at=attempt.submitted_at,
    )
    CertificateEvent.objects.create(certificate=cert, action=CertificateEvent.Action.ISSUED, actor=actor)
    audit.record("certificate.issued", actor=actor or attempt.user, target=cert, details={"code": cert.code})
    return cert, True


@transaction.atomic
def revoke(cert, *, actor, reason, request=None):
    cert = Certificate.objects.select_for_update().get(pk=cert.pk)
    if not cert.is_valid:
        return cert
    cert.status = Certificate.Status.REVOKED
    cert.revoked_at = timezone.now()
    cert.revoked_by = actor
    cert.revoke_reason = reason[:300]
    cert.save(update_fields=["status", "revoked_at", "revoked_by", "revoke_reason"])
    CertificateEvent.objects.create(certificate=cert, action=CertificateEvent.Action.REVOKED, actor=actor, note=reason[:300])
    audit.record("certificate.revoked", request=request, actor=actor, target=cert, details={"reason": reason[:300]})
    return cert


@transaction.atomic
def reissue(cert, *, actor, reason, request=None):
    """Replace a certificate (e.g. corrected name): the old one is revoked and points to the new one."""
    cert = Certificate.objects.select_for_update().get(pk=cert.pk)
    if not cert.is_valid:
        raise ValueError("Only a valid certificate can be reissued")
    revoke(cert, actor=actor, reason=reason, request=request)
    new = Certificate.objects.create(
        user=cert.user, program=cert.program, attempt=cert.attempt, holder_name=holder_name_for(cert.user),
        program_title_ar=cert.program.title_ar, program_title_en=cert.program.title_en,
        score=cert.score, completed_at=cert.completed_at,
    )
    cert.replaced_by = new
    cert.save(update_fields=["replaced_by"])
    CertificateEvent.objects.create(certificate=new, action=CertificateEvent.Action.REISSUED, actor=actor,
                                    note=f"{cert.code}: {reason}"[:300])
    audit.record("certificate.reissued", request=request, actor=actor, target=new,
                 details={"replaces": cert.code, "reason": reason[:300]})
    return new
