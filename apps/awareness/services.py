"""Business rules of the experience: participation, scene progress, assessment, certificates."""

from django.db import transaction
from django.utils import timezone

from apps.core import audit

from . import content
from .models import (
    AssessmentAttempt,
    AwarenessCertificate,
    CertificateEvent,
    Experience,
    Participation,
)


class JourneyError(Exception):
    """A request that breaks a rule of the journey. `code` is stable and shown to the frontend."""

    def __init__(self, code, status=409):
        super().__init__(code)
        self.code = code
        self.status = status


_synced_hash = None


def current_experience():
    """The Experience row for the loaded content, created or updated when the content file changes."""
    global _synced_hash
    data = content.load()
    if _synced_hash == data["hash"]:
        experience = Experience.objects.filter(slug=data["slug"]).first()
        if experience is not None:
            return experience
    experience, _created = Experience.objects.update_or_create(
        slug=data["slug"],
        defaults={
            "title_ar": data["title"]["ar"],
            "title_en": data["title"]["en"],
            "content_version": data["version"],
            "content_hash": data["hash"],
            "pass_mark": data["pass_mark"],
            "question_count": len(data["questions"]),
            "scene_count": len(data["scenes"]),
        },
    )
    _synced_hash = data["hash"]
    return experience


def start_or_resume(employee, *, name, language, verified_at):
    """Called after a successful email verification. The typed name and language apply until the employee passes;
    after that the certificate's name is fixed (an administrator can reissue it)."""
    experience = current_experience()
    participation, created = Participation.objects.select_for_update().get_or_create(
        experience=experience, employee=employee,
        defaults={
            "display_name": name, "language": language, "content_version": experience.content_version,
            "verified_at": verified_at, "last_activity_at": verified_at,
        },
    )
    if not created:
        participation.verified_at = verified_at
        participation.last_activity_at = verified_at
        participation.language = language
        fields = ["verified_at", "last_activity_at", "language"]
        if participation.status != Participation.Status.PASSED and name:
            participation.display_name = name
            fields.append("display_name")
        participation.save(update_fields=fields)
    employee.email_verified_at = verified_at
    employee.save(update_fields=["email_verified_at", "updated_at"])
    return participation


def scenes_done(participation):
    seen = set(participation.scenes_seen)
    return all(key in seen for key in content.scene_keys())


def stage(participation):
    if participation.status == Participation.Status.PASSED:
        return "passed"
    return "assessment" if scenes_done(participation) else "scenes"


def open_attempt(participation):
    return participation.attempts.filter(submitted_at__isnull=True).order_by("-number").first()


def attempt_state(attempt):
    if attempt is None:
        return None
    return {
        "number": attempt.number,
        "answered": {key: {"option": value["option"], "correct": value["correct"]} for key, value in attempt.answers.items()},
        "total": attempt.total,
        "open": attempt.is_open,
    }


def certificate_for(participation):
    return participation.certificates.filter(status=AwarenessCertificate.Status.VALID).first()


def certificate_state(cert):
    if cert is None:
        return None
    from .certificate_pdf import verify_url

    return {
        "id": cert.public_id,
        "holder_name": cert.holder_name,
        "language": cert.language,
        "title": {"ar": cert.experience_title_ar, "en": cert.experience_title_en},
        "completed_on": timezone.localtime(cert.completed_at).date().isoformat(),
        "issued_on": timezone.localtime(cert.issued_at).date().isoformat(),
        "status": cert.status,
        "verify_url": verify_url(cert),
    }


def journey_state(participation):
    data = content.load()
    last = participation.attempts.order_by("-number").first()
    return {
        "participant": {"name": participation.display_name, "language": participation.language,
                        "name_needed": not participation.display_name.strip()},
        "content_version": data["version"],
        "stage": stage(participation),
        "scenes_seen": [key for key in content.scene_keys() if key in participation.scenes_seen],
        "scene_count": len(data["scenes"]),
        "question_count": len(data["questions"]),
        "pass_mark": data["pass_mark"],
        "attempts": participation.attempts_count,
        "attempt": attempt_state(last),
        "last_result": None if last is None or last.is_open else {
            "correct": last.correct_count, "total": last.total, "passed": bool(last.passed),
            "review": _review_scenes(last),
        },
        "certificate": certificate_state(certificate_for(participation)),
    }


def _touch(participation, *fields):
    participation.last_activity_at = timezone.now()
    participation.save(update_fields=["last_activity_at", *fields])


def update_profile(participation, *, name=None, language=None):
    fields = []
    if language in ("ar", "en") and language != participation.language:
        participation.language = language
        fields.append("language")
    if name is not None and name != participation.display_name:
        if participation.status == Participation.Status.PASSED:
            raise JourneyError("name_locked")
        participation.display_name = name
        fields.append("display_name")
    if fields:
        _touch(participation, *fields)
    return participation


@transaction.atomic
def mark_scene(participation, scene_key):
    if scene_key not in content.scene_keys():
        raise JourneyError("unknown_scene", 400)
    participation = Participation.objects.select_for_update().get(pk=participation.pk)
    fields = []
    if scene_key not in participation.scenes_seen:
        participation.scenes_seen = [*participation.scenes_seen, scene_key]
        fields.append("scenes_seen")
    if scenes_done(participation) and participation.scenes_completed_at is None:
        participation.scenes_completed_at = timezone.now()
        fields.append("scenes_completed_at")
    _touch(participation, *fields)
    return participation


def _require_assessment_open(participation):
    if participation.status == Participation.Status.PASSED:
        raise JourneyError("already_completed")
    if not participation.experience.is_open:
        raise JourneyError("experience_closed", 403)
    if not scenes_done(participation):
        raise JourneyError("scenes_incomplete")


@transaction.atomic
def answer(participation, question_key, option_key):
    participation = Participation.objects.select_for_update().select_related("experience").get(pk=participation.pk)
    _require_assessment_open(participation)
    item = content.question(question_key)
    if item is None:
        raise JourneyError("unknown_question", 400)
    if option_key not in item["en"]["options"]:
        raise JourneyError("unknown_option", 400)
    attempt = open_attempt(participation)
    if attempt is None:
        attempt = AssessmentAttempt.objects.create(
            participation=participation, number=participation.attempts_count + 1,
            content_version=content.load()["version"], total=len(content.question_keys()),
        )
    stored = attempt.answers.get(question_key)
    if stored is None:  # the first answer counts; repeats return the stored result
        stored = {"option": option_key, "correct": option_key == item["answer"], "at": timezone.now().isoformat()}
        attempt.answers = {**attempt.answers, question_key: stored}
        attempt.save(update_fields=["answers"])
    _touch(participation)
    return {
        "question": question_key,
        "option": stored["option"],
        "correct": stored["correct"],
        "correct_option": item["answer"],
        "explain": content.explanation(question_key),
        "answered": len(attempt.answers),
        "total": attempt.total,
    }


def _review_scenes(attempt):
    """Scenes to revisit after a failed attempt, in the order the experience presents them.

    Never rely on the order of `attempt.answers`: PostgreSQL's jsonb does not preserve key order."""
    wrong = {key for key, value in attempt.answers.items() if not value["correct"]}
    scenes = {content.question(key)["scene"] for key in wrong if content.question(key)}
    return [key for key in content.scene_keys() if key in scenes]


@transaction.atomic
def submit(participation, *, request=None):
    participation = Participation.objects.select_for_update().select_related("experience", "employee").get(pk=participation.pk)
    _require_assessment_open(participation)
    attempt = open_attempt(participation)
    if attempt is None:
        raise JourneyError("no_open_attempt")
    if set(attempt.answers) != set(content.question_keys()):
        raise JourneyError("assessment_incomplete")
    if not participation.display_name.strip():
        raise JourneyError("name_required")
    pass_mark = content.load()["pass_mark"]
    attempt.correct_count = sum(1 for value in attempt.answers.values() if value["correct"])
    attempt.passed = attempt.correct_count >= pass_mark
    attempt.submitted_at = timezone.now()
    attempt.save(update_fields=["correct_count", "passed", "submitted_at"])

    participation.attempts_count += 1
    participation.best_correct = max(participation.best_correct or 0, attempt.correct_count)
    fields = ["attempts_count", "best_correct"]
    cert = None
    if attempt.passed:
        participation.status = Participation.Status.PASSED
        participation.completed_at = attempt.submitted_at
        fields += ["status", "completed_at"]
    _touch(participation, *fields)
    audit.record("awareness.assessment_submitted", request=request, target=participation.employee, details={
        "attempt": attempt.number, "correct": attempt.correct_count, "total": attempt.total, "passed": attempt.passed,
    })
    if attempt.passed:
        cert, _created = issue_certificate(participation, attempt, request=request)
    return {
        "passed": attempt.passed,
        "correct": attempt.correct_count,
        "total": attempt.total,
        "pass_mark": pass_mark,
        "review": _review_scenes(attempt),
        "certificate": certificate_state(cert),
    }


# ---- Certificates --------------------------------------------------------------------------------------------


@transaction.atomic
def issue_certificate(participation, attempt, *, request=None):
    """Idempotent: returns the existing valid certificate if there is one."""
    existing = AwarenessCertificate.objects.select_for_update().filter(
        participation=participation, status=AwarenessCertificate.Status.VALID
    ).first()
    if existing:
        return existing, False
    if not attempt.passed:
        raise JourneyError("not_passed")
    experience = participation.experience
    cert = AwarenessCertificate.objects.create(
        participation=participation, attempt=attempt, holder_name=participation.display_name,
        language=participation.language, experience_title_ar=experience.title_ar,
        experience_title_en=experience.title_en, content_version=attempt.content_version,
        correct_count=attempt.correct_count, total=attempt.total, completed_at=attempt.submitted_at,
    )
    CertificateEvent.objects.create(certificate=cert, action=CertificateEvent.Action.ISSUED)
    audit.record("awareness.certificate_issued", request=request, target=participation.employee,
                 details={"certificate": cert.public_id})
    _email_certificate_on_commit(cert)
    return cert, True


def _email_certificate_on_commit(cert, *, reissued=False):
    """Queue the certificate email. Only ever called after the backend has created the certificate row, inside the
    same transaction: if the transaction rolls back, the outbox row disappears with it and nothing is sent."""
    from apps.outbox import service as outbox
    from apps.outbox.models import OutboundEmail

    employee = cert.participation.employee
    kind = OutboundEmail.Kind.CERTIFICATE_REISSUED if reissued else OutboundEmail.Kind.CERTIFICATE
    outbox.enqueue(kind, to_email=employee.email, language=cert.language, idempotency_key=f"certificate:{cert.pk}",
                   person=employee, certificate=cert)


@transaction.atomic
def revoke_certificate(cert, *, actor, reason, request=None, reopen=True):
    """Revoke a certificate. With `reopen` (a plain revocation, not a reissue) the employee is no longer counted as
    having completed the experience: reminders reach them again and they can retake the questions."""
    cert = AwarenessCertificate.objects.select_for_update().get(pk=cert.pk)
    if not cert.is_valid:
        return cert
    cert.status = AwarenessCertificate.Status.REVOKED
    cert.revoked_at = timezone.now()
    cert.revoked_by = actor
    cert.revoke_reason = reason[:300]
    cert.save(update_fields=["status", "revoked_at", "revoked_by", "revoke_reason"])
    CertificateEvent.objects.create(certificate=cert, action=CertificateEvent.Action.REVOKED, actor=actor, note=reason[:300])
    audit.record("awareness.certificate_revoked", request=request, actor=actor, target=cert, details={"reason": reason[:300]})
    if reopen:
        participation = Participation.objects.select_for_update().get(pk=cert.participation_id)
        still_certified = participation.certificates.filter(status=AwarenessCertificate.Status.VALID).exists()
        if participation.status == Participation.Status.PASSED and not still_certified:
            participation.status = Participation.Status.IN_PROGRESS
            participation.completed_at = None
            participation.save(update_fields=["status", "completed_at"])
    return cert


@transaction.atomic
def reissue_certificate(cert, *, actor, reason, holder_name=None, request=None):
    """Replace a valid certificate (for example to correct the name). The old one is revoked and points to it."""
    cert = AwarenessCertificate.objects.select_for_update().select_related("participation").get(pk=cert.pk)
    if not cert.is_valid:
        raise JourneyError("not_valid")
    revoke_certificate(cert, actor=actor, reason=reason, request=request, reopen=False)
    name = holder_name or cert.holder_name
    participation = cert.participation
    if name != participation.display_name:
        participation.display_name = name
        participation.save(update_fields=["display_name"])
    new = AwarenessCertificate.objects.create(
        participation=participation, attempt=cert.attempt, holder_name=name, language=cert.language,
        experience_title_ar=cert.experience_title_ar, experience_title_en=cert.experience_title_en,
        content_version=cert.content_version, correct_count=cert.correct_count, total=cert.total,
        completed_at=cert.completed_at,
    )
    cert.replaced_by = new
    cert.save(update_fields=["replaced_by"])
    CertificateEvent.objects.create(certificate=new, action=CertificateEvent.Action.REISSUED, actor=actor,
                                    note=f"{cert.public_id}: {reason}"[:300])
    audit.record("awareness.certificate_reissued", request=request, actor=actor, target=new,
                 details={"replaces": cert.public_id, "reason": reason[:300]})
    _email_certificate_on_commit(new, reissued=True)
    return new
