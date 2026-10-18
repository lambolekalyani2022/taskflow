from django.db import models

from organizations.models import Organization
import uuid


PLAN_LIMITS = {
    'free': {'projects': 3, 'members': 5},
    'pro': {'projects': None, 'members': None},  # None means unlimited
}


class Subscription(models.Model):
    class Plan(models.TextChoices):
        FREE = 'free', 'Free'
        PRO = 'pro', 'Pro'

    organization = models.OneToOneField(
        Organization,
        on_delete=models.CASCADE,
        related_name='subscription',
    )
    plan = models.CharField(max_length=10, choices=Plan.choices, default=Plan.FREE)
    stripe_customer_id = models.CharField(max_length=100, blank=True)
    stripe_subscription_id = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=30, default='active')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.organization.name}: {self.plan}"
    
class PaymentSession(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PAID = 'paid', 'Paid'

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='payment_sessions',
    )
    plan = models.CharField(max_length=10, default='pro')
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.organization.name} - {self.plan} ({self.status})"