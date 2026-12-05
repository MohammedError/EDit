import smtplib
from datetime import date, timedelta

import pytest
from anymail.signals import AnymailTrackingEvent, tracking
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from apps.campaigns import email_service, services
from apps.campaigns.models import Campaign, Message, ProviderVerification
from apps.campaigns.rendering import render_campaign_email
from apps.core.models import AuditLog
from apps.people.models import Employee


@pytest.fixture
def campaign(admin_user):
    return Campaign.objects.create(
        name="Digital awareness invite",
        subject_ar="دعوة للمشاركة في {{course_name}}",
        body_ar="مرحباً {{first_name}}،\n\nنرجو الإكمال قبل {{due_date}}.",
        cta_label_ar="ابدأ البرنامج",
        subject_en="You're invited: {{course_name}}",
        body_en="Hello {{first_name}},\n\nPlease finish by {{due_date}}.",
        cta_label_en="Start the program",
        cta_url="https://academy.example.com/programs/1",
        course_name_ar="برنامج التوعية الرقمية",
        course_name_en="Digital Awareness Program",
        due_date=date(2027, 1, 15),
        created_by=admin_user,
    )


def run_queue():
    """Deliver every queued message the way a Celery worker would."""
    for pk in Message.objects.filter(status=Message.Status.QUEUED).values_list("pk", flat=True):
        services.deliver(pk)


def make_due(msg):
    """Pretend the back-off / hold time has passed."""
    Message.objects.filter(pk=msg.pk).update(next_attempt_at=timezone.now() - timedelta(seconds=1))


def launch_now(campaign, user, django_capture_on_commit_callbacks):
    from apps.campaigns.audience import audience_breakdown

    count = audience_breakdown(campaign)["eligible"]
    with django_capture_on_commit_callbacks(execute=True):
        services.launch(campaign, user, confirmed_count=count)
    return count


@pytest.mark.django_db
class TestRendering:
    def test_each_language_gets_its_own_template(self, campaign):
        ar = render_campaign_email(campaign, first_name="نورة", language="ar")
        en = render_campaign_email(campaign, first_name="James", language="en")
        assert ar.subject == "دعوة للمشاركة في برنامج التوعية الرقمية"
        assert 'dir="rtl"' in ar.html and 'lang="ar"' in ar.html
        assert "مرحباً نورة" in ar.html and "يناير" in ar.html  # Arabic month name
        assert en.subject == "You're invited: Digital Awareness Program"
        assert 'dir="ltr"' in en.html and "Hello James" in en.html and "January" in en.html
        assert "Start the program" in en.html and "https://academy.example.com/programs/1" in en.text

    def test_variables_are_escaped_and_templates_not_executed(self, campaign):
        campaign.body_en = "Hi {{first_name}} {% load static %} {{ settings.SECRET_KEY }}"
        html = render_campaign_email(campaign, first_name="<script>alert(1)</script>", language="en").html
        assert "<script>alert(1)</script>" not in html
        assert "&lt;script&gt;" in html
        assert "{% load static %}" in html  # admin text is literal, never evaluated

    def test_subject_cannot_inject_headers(self, campaign):
        campaign.subject_en = "Hello\r\nBcc: victim@example.org"
        assert "\n" not in render_campaign_email(campaign, first_name="X", language="en").subject

    def test_unknown_variables_rejected_by_form(self, admin_user):
        from apps.campaigns.forms import CampaignForm

        form = CampaignForm(
            data={
                "name": "x", "kind": "awareness", "audience": "all",
                "subject_ar": "مرحبا {{password}}", "body_ar": "نص", "subject_en": "Hi", "body_en": "Body",
            },
            user=admin_user,
        )
        assert not form.is_valid()
        assert "subject_ar" in form.errors


@pytest.mark.django_db
class TestAudience:
    def test_inactive_and_bounced_are_excluded(self, campaign, roster):
        from apps.campaigns.audience import audience_breakdown

        b = audience_breakdown(campaign)
        assert b == {
            "targeted": 5, "eligible": 3, "eligible_ar": 2, "eligible_en": 1,
            "excluded_inactive": 1, "excluded_undeliverable": 1,
        }

    def test_department_targeting(self, campaign, roster):
        from apps.campaigns.audience import eligible_employees

        campaign.audience = Campaign.Audience.DEPARTMENTS
        campaign.save()
        campaign.departments.set([roster[0].department])
        assert {e.email for e in eligible_employees(campaign)} == {"nora@example.com", "james@example.com"}


@pytest.mark.django_db
class TestLaunchAndDelivery:
    def test_full_flow_sends_one_private_email_per_recipient_in_their_language(
        self, campaign, roster, admin_user, django_capture_on_commit_callbacks, _no_broker
    ):
        count = launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        assert count == 3
        assert len(_no_broker) == 3  # one background task per message
        run_queue()
        assert len(mail.outbox) == 3
        for msg in mail.outbox:
            assert len(msg.to) == 1 and not msg.cc and not msg.bcc  # nobody sees other recipients
        by_to = {m.to[0]: m for m in mail.outbox}
        assert by_to["nora@example.com"].subject.startswith("دعوة")
        assert by_to["james@example.com"].subject.startswith("You're invited")
        assert "bounced@example.com" not in by_to and "former@example.com" not in by_to
        campaign.refresh_from_db()
        assert campaign.status == Campaign.Status.COMPLETED and campaign.finished_at
        assert set(campaign.messages.values_list("status", flat=True)) == {Message.Status.SENT}
        assert campaign.test_mode is True
        assert AuditLog.objects.filter(action="campaign.launch", target_id=str(campaign.pk)).exists()

    def test_wrong_confirmation_count_blocks_launch(self, campaign, roster, admin_user):
        with pytest.raises(services.CampaignError) as exc:
            services.launch(campaign, admin_user, confirmed_count=99)
        assert exc.value.code == "count_mismatch"
        assert not Message.objects.exists()

    def test_cannot_launch_twice(self, campaign, roster, admin_user, django_capture_on_commit_callbacks):
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        with pytest.raises(services.CampaignError):
            services.launch(campaign, admin_user, confirmed_count=3)
        assert Message.objects.count() == 3

    def test_duplicate_task_delivery_sends_only_once(self, campaign, roster, admin_user, django_capture_on_commit_callbacks):
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        msg = Message.objects.first()
        services.deliver(msg.pk)
        services.deliver(msg.pk)  # e.g. a redelivered Celery task
        assert len([m for m in mail.outbox if m.to == [msg.recipient_email]]) == 1

    def test_crash_mid_send_is_never_resent_automatically(self, campaign, roster, admin_user, django_capture_on_commit_callbacks):
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        msg = Message.objects.first()
        # Simulate: worker claimed the message, then died before recording the result.
        Message.objects.filter(pk=msg.pk).update(claimed_at=timezone.now() - timedelta(minutes=30), attempts=1)
        assert services.deliver(msg.pk) is None
        services.recover_stuck()
        msg.refresh_from_db()
        assert msg.status == Message.Status.FAILED and msg.error_code == "outcome_unknown"
        assert not any(m.to == [msg.recipient_email] for m in mail.outbox)

    def test_temporary_failure_is_retried_then_succeeds(
        self, campaign, roster, admin_user, django_capture_on_commit_callbacks, monkeypatch
    ):
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        msg = Message.objects.first()
        real_send = email_service.send
        calls = {"n": 0}

        def flaky(email, message_id, connection=None):
            calls["n"] += 1
            if calls["n"] == 1:
                return email_service.SendResult(False, temporary=True, error_code="connection", error="timeout")
            return real_send(email, message_id, connection)

        monkeypatch.setattr(email_service, "send", flaky)
        assert services.deliver(msg.pk) == 60  # back-off before retry
        msg.refresh_from_db()
        assert msg.status == Message.Status.QUEUED and msg.claimed_at is None and msg.error_code == "connection"
        assert services.deliver(msg.pk) is None  # a duplicate task during back-off does nothing
        assert len([m for m in mail.outbox if m.to == [msg.recipient_email]]) == 0
        make_due(msg)
        assert services.deliver(msg.pk) is None
        msg.refresh_from_db()
        assert msg.status == Message.Status.SENT and msg.attempts == 2 and msg.error_code == ""

    def test_attempts_are_capped(self, campaign, roster, admin_user, django_capture_on_commit_callbacks, monkeypatch, settings):
        settings.EMAIL_MAX_ATTEMPTS = 2
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        msg = Message.objects.first()
        monkeypatch.setattr(
            email_service, "send",
            lambda *a, **k: email_service.SendResult(False, temporary=True, error_code="connection", error="down"),
        )
        assert services.deliver(msg.pk) is not None
        make_due(msg)
        assert services.deliver(msg.pk) is None
        msg.refresh_from_db()
        assert msg.status == Message.Status.FAILED and msg.attempts == 2

    def test_backoff_wait_is_not_treated_as_lost(
        self, campaign, roster, admin_user, django_capture_on_commit_callbacks, monkeypatch, _no_broker
    ):
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        msg = Message.objects.first()
        monkeypatch.setattr(
            email_service, "send",
            lambda *a, **k: email_service.SendResult(False, temporary=True, error_code="connection", error="down"),
        )
        services.deliver(msg.pk)
        msg.refresh_from_db()
        # Even if the original queue time is long ago, a message waiting out its back-off is left alone.
        Message.objects.filter(pk=msg.pk).update(queued_at=timezone.now() - timedelta(hours=2))
        before = len(_no_broker)
        services.recover_stuck()
        assert len(_no_broker) == before
        # Well after the retry time, a lost retry is re-enqueued exactly once.
        Message.objects.filter(pk=msg.pk).update(next_attempt_at=timezone.now() - timedelta(minutes=20))
        services.recover_stuck()
        services.recover_stuck()
        assert len(_no_broker) == before + 1


@pytest.mark.django_db
class TestDailyLimit:
    def test_messages_over_the_daily_limit_wait_for_tomorrow(
        self, campaign, roster, admin_user, django_capture_on_commit_callbacks, settings
    ):
        settings.EMAIL_DAILY_LIMIT = 2
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        run_queue()
        assert len(mail.outbox) == 2
        held = Message.objects.get(status=Message.Status.QUEUED)
        assert held.error_code == "daily_limit" and held.attempts == 0 and held.claimed_at is None
        assert timezone.localtime(held.next_attempt_at).date() == timezone.localdate() + timedelta(days=1)
        campaign.refresh_from_db()
        assert campaign.status == Campaign.Status.SENDING  # not finished, not failed

        # Next day: yesterday's sends no longer count, and the held message goes out.
        Message.objects.filter(status=Message.Status.SENT).update(sent_at=timezone.now() - timedelta(days=1))
        make_due(held)
        services.deliver(held.pk)
        held.refresh_from_db()
        assert held.status == Message.Status.SENT and held.attempts == 1 and held.error_code == ""
        assert len(mail.outbox) == 3
        campaign.refresh_from_db()
        assert campaign.status == Campaign.Status.COMPLETED

    def test_zero_means_unlimited(self, campaign, roster, admin_user, django_capture_on_commit_callbacks, settings):
        settings.EMAIL_DAILY_LIMIT = 0
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        run_queue()
        assert len(mail.outbox) == 3

    def test_smtp_permanent_rejection_marks_address(self, campaign, roster, admin_user, django_capture_on_commit_callbacks, monkeypatch):
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        msg = Message.objects.select_related("employee").first()

        class Refusing:
            def send_messages(self, messages):
                raise smtplib.SMTPRecipientsRefused({msg.recipient_email: (550, b"No such user")})

            def open(self):
                return True

            def close(self):
                pass

        monkeypatch.setattr(email_service, "open_connection", lambda: Refusing())
        services.deliver(msg.pk)
        msg.refresh_from_db()
        assert msg.status == Message.Status.FAILED and msg.error_code == "recipient_refused"
        assert Employee.objects.get(pk=msg.employee_id).email_status == Employee.EmailStatus.REJECTED

    def test_retry_failed_requeues_but_never_unknown_by_default(
        self, campaign, roster, admin_user, django_capture_on_commit_callbacks
    ):
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        a, b, c = Message.objects.all()
        Message.objects.filter(pk=a.pk).update(status=Message.Status.FAILED, error_code="connection")
        Message.objects.filter(pk=b.pk).update(status=Message.Status.FAILED, error_code="outcome_unknown")
        with django_capture_on_commit_callbacks(execute=True):
            assert services.retry_failed(campaign, admin_user) == 1
        a.refresh_from_db()
        b.refresh_from_db()
        assert a.status == Message.Status.QUEUED and b.status == Message.Status.FAILED

    def test_scheduled_campaign_dispatches_when_due(self, campaign, roster, admin_user, django_capture_on_commit_callbacks):
        at = timezone.now() + timedelta(hours=1)
        services.launch(campaign, admin_user, confirmed_count=3, scheduled_at=at)
        campaign.refresh_from_db()
        assert campaign.status == Campaign.Status.SCHEDULED and not Message.objects.exists()
        services.dispatch_due()
        assert not Message.objects.exists()  # not yet due
        Campaign.objects.filter(pk=campaign.pk).update(scheduled_at=timezone.now() - timedelta(minutes=1))
        with django_capture_on_commit_callbacks(execute=True):
            services.dispatch_due()
        assert Message.objects.filter(status=Message.Status.QUEUED).count() == 3

    def test_employee_deactivated_after_queueing_is_not_emailed(
        self, campaign, roster, admin_user, django_capture_on_commit_callbacks
    ):
        launch_now(campaign, admin_user, django_capture_on_commit_callbacks)
        msg = Message.objects.select_related("employee").first()
        Employee.objects.filter(pk=msg.employee_id).update(employment_status=Employee.EmploymentStatus.INACTIVE)
        services.deliver(msg.pk)
        msg.refresh_from_db()
        assert msg.status == Message.Status.FAILED and msg.error_code == "recipient_ineligible"
        assert not mail.outbox


@pytest.mark.django_db
class TestProviderSafety:
    def test_real_sending_blocked_until_provider_verified(self, campaign, roster, admin_user, settings):
        settings.EMAIL_TEST_MODE = False
        with pytest.raises(services.CampaignError) as exc:
            services.launch(campaign, admin_user, confirmed_count=3)
        assert exc.value.code == "provider_not_verified"

    def test_verification_code_flow_enables_real_sending(self, admin_user, settings):
        settings.EMAIL_TEST_MODE = False
        result = services.start_provider_verification(admin_user)
        assert result.ok and mail.outbox[-1].to == [admin_user.email]
        code = "".join(ch for ch in mail.outbox[-1].body if ch.isdigit())[:6]
        assert not services.confirm_provider_verification(admin_user, "000000" if code != "000000" else "111111")
        assert services.confirm_provider_verification(admin_user, code)
        assert email_service.provider_verified() and email_service.can_send_for_real()

    def test_changing_provider_config_invalidates_verification(self, admin_user, settings):
        settings.EMAIL_TEST_MODE = False
        ProviderVerification.objects.create(
            fingerprint=email_service.provider_fingerprint(), sent_to=admin_user.email,
            code_hash="x", created_by=admin_user, verified_at=timezone.now(),
        )
        assert email_service.provider_verified()
        settings.EMAIL_HOST = "smtp.other-provider.example"
        assert not email_service.provider_verified()

    def test_verification_locks_after_five_wrong_codes(self, admin_user, settings):
        settings.EMAIL_TEST_MODE = False
        services.start_provider_verification(admin_user)
        code = "".join(ch for ch in mail.outbox[-1].body if ch.isdigit())[:6]
        wrong = "999999" if code != "999999" else "888888"
        for _ in range(5):
            services.confirm_provider_verification(admin_user, wrong)
        assert not services.confirm_provider_verification(admin_user, code)

    def test_test_email_goes_only_to_the_admin(self, campaign, roster, admin_client, admin_user):
        admin_client.post(reverse("campaigns:test", args=[campaign.pk]), {"language": "ar"})
        assert len(mail.outbox) == 1
        assert mail.outbox[0].to == [admin_user.email]
        assert mail.outbox[0].subject.startswith("[TEST]")
        assert not Message.objects.exists()


@pytest.mark.django_db
class TestWebhooks:
    def _sent(self, campaign, admin_user, capture):
        launch_now(campaign, admin_user, capture)
        run_queue()
        return Message.objects.select_related("employee").first()

    def test_delivered_event_updates_status(self, campaign, roster, admin_user, django_capture_on_commit_callbacks):
        msg = self._sent(campaign, admin_user, django_capture_on_commit_callbacks)
        tracking.send(sender=object, event=AnymailTrackingEvent(event_type="delivered", message_id=msg.provider_message_id), esp_name="Test")
        msg.refresh_from_db()
        assert msg.status == Message.Status.DELIVERED and msg.delivered_at

    def test_bounce_suppresses_address_for_future_campaigns(self, campaign, roster, admin_user, django_capture_on_commit_callbacks):
        msg = self._sent(campaign, admin_user, django_capture_on_commit_callbacks)
        tracking.send(
            sender=object,
            event=AnymailTrackingEvent(event_type="bounced", message_id=msg.provider_message_id, description="Mailbox does not exist"),
            esp_name="Test",
        )
        msg.refresh_from_db()
        assert msg.status == Message.Status.BOUNCED
        employee = Employee.objects.get(pk=msg.employee_id)
        assert employee.email_status == Employee.EmailStatus.BOUNCED
        # A late "delivered" event must not overwrite the bounce
        tracking.send(sender=object, event=AnymailTrackingEvent(event_type="delivered", message_id=msg.provider_message_id), esp_name="Test")
        msg.refresh_from_db()
        assert msg.status == Message.Status.BOUNCED
        from apps.campaigns.audience import eligible_employees

        new = Campaign.objects.create(name="Next", subject_ar="a", body_ar="b", subject_en="c", body_en="d", created_by=admin_user)
        assert employee not in eligible_employees(new)

    def test_webhook_endpoint_requires_secret(self, client, settings):
        settings.ANYMAIL = {**settings.ANYMAIL, "WEBHOOK_SECRET": "hook:s3cret"}
        response = client.post("/webhooks/email/postmark/tracking/", data="{}", content_type="application/json")
        assert response.status_code in (400, 401, 403)
