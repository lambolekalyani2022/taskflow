from rest_framework.exceptions import PermissionDenied

from .models import Subscription, PLAN_LIMITS


def get_plan(organization):
    subscription, _ = Subscription.objects.get_or_create(organization=organization)
    return subscription.plan


def check_limit(organization, resource, current_count):
    """Raise a 403 if the organization has reached its plan limit."""
    limit = PLAN_LIMITS[get_plan(organization)][resource]
    if limit is not None and current_count >= limit:
        raise PermissionDenied(
            f"Your plan allows up to {limit} {resource}. Upgrade to Pro for unlimited."
        )