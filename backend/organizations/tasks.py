from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import Invitation


@shared_task
def add(x, y):
    return x + y


@shared_task
def send_invitation_email(invitation_id):
    invitation = Invitation.objects.select_related(
        'organization', 'invited_by'
    ).get(pk=invitation_id)

    link = f"{settings.FRONTEND_URL}/accept-invite/{invitation.token}"
    inviter = invitation.invited_by.email if invitation.invited_by else 'Someone'

    send_mail(
        subject=f"You're invited to join {invitation.organization.name} on TaskFlow",
        message=(
            f"{inviter} invited you to join "
            f"{invitation.organization.name} as {invitation.role}.\n\n"
            f"Accept the invitation: {link}\n\n"
            f"This link expires in 7 days."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[invitation.email],
    )