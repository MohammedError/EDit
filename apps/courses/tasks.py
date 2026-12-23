from celery import shared_task


@shared_task(ignore_result=True)
def add_newcomers():
    """Once a day: people who joined or moved into a unit get the training assigned to it, each on their own date."""
    from .assigning import add_newcomers as run

    return run()


@shared_task(ignore_result=True)
def check_course_links(course_id):
    """Open every link a course cites and remember which ones fail (see links.py)."""
    from .links import run

    run(course_id)
