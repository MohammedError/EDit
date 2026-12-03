from celery import shared_task

from . import magic_link


@shared_task(ignore_result=True)
def request_sign_in_link(email, ip, next_url=""):
    # Runs in the background so the web response takes the same time for known and unknown addresses.
    magic_link.request_link(email, ip=ip, next_url=next_url)
