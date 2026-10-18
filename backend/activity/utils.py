from .models import Activity


def log_activity(organization, actor, message):
    Activity.objects.create(
        organization=organization,
        actor=actor,
        message=message,
    )