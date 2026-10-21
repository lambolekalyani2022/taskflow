from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Task


@shared_task
def send_due_reminders():
    today = timezone.localdate()
    tomorrow = today + timedelta(days=1)

    due_tasks = Task.objects.filter(
        due_date__range=(today, tomorrow),
        assignee__isnull=False,
    ).exclude(status=Task.Status.DONE).select_related('assignee', 'project')

    sent = 0
    for task in due_tasks:
        send_mail(
            subject=f"Reminder: '{task.title}' is due {task.due_date}",
            message=(
                f"Hi,\n\nYour task '{task.title}' in project "
                f"'{task.project.name}' is due on {task.due_date}.\n\n"
                f"Status: {task.get_status_display()}"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[task.assignee.email],
        )
        sent += 1
    return f"{sent} reminders sent"