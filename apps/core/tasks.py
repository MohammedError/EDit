import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(ignore_result=True)
def offsite_backup():
    """Every hour at twenty past: when the newest backup has no copy yet, store an encrypted, verified one in the Academy
    mailbox (apps/core/offsite.py). A new backup is written once a day, so this uploads once a day."""
    from django.conf import settings

    from . import offsite

    if not getattr(settings, "OFFSITE_BACKUP_KEY", ""):
        return "off"
    try:
        path = offsite.newest_without_copy()
        if path is None:
            return "up to date"
        facts = offsite.upload(path)
        logger.warning("offsite backup stored and verified: %s", facts["name"])
        return facts["name"]
    except Exception as exc:  # noqa: BLE001 - reported, retried tomorrow; the local backups are unaffected
        logger.error("offsite backup failed: %s", type(exc).__name__)
        return "failed"
