import json

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from organizations.models import Organization, Membership
from organizations.permissions import get_membership
from .gateway import checkout_url_for, verify_signature
from .models import Subscription, PaymentSession, PLAN_LIMITS

class CreateCheckoutSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, org_id):
        membership = get_membership(request.user, org_id)
        if membership is None or membership.role != Membership.Role.OWNER:
            return Response(
                {'detail': 'Only the owner can manage billing.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        organization = get_object_or_404(Organization, pk=org_id)
        subscription, _ = Subscription.objects.get_or_create(organization=organization)

        if subscription.plan == Subscription.Plan.PRO:
            return Response(
                {'detail': 'This organization is already on the Pro plan.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        session = PaymentSession.objects.create(organization=organization, plan='pro')
        return Response({
            'session_token': str(session.token),
            'checkout_url': checkout_url_for(session),
        })


class MockWebhookView(APIView):
    # the gateway is not a logged-in user; trust comes from the signature
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        signature = request.headers.get('X-Signature', '')
        raw_body = request.body

        if not verify_signature(raw_body, signature):
            return Response({'detail': 'Invalid signature.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            data = json.loads(raw_body)
            token = data['session_token']
        except (ValueError, KeyError):
            return Response({'detail': 'Bad payload.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            session = PaymentSession.objects.select_related('organization').get(token=token)
        except (PaymentSession.DoesNotExist, ValueError):
            return Response({'detail': 'Unknown session.'}, status=status.HTTP_404_NOT_FOUND)

        if session.status == PaymentSession.Status.PAID:
            # webhooks can be delivered twice; handling it again must be harmless
            return Response({'detail': 'Already processed.'})

        with transaction.atomic():
            subscription, _ = Subscription.objects.get_or_create(organization=session.organization)
            subscription.plan = Subscription.Plan.PRO
            subscription.status = 'active'
            subscription.save()
            session.status = PaymentSession.Status.PAID
            session.save()

        return Response({'detail': 'Plan upgraded to Pro.'})

class BillingStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, org_id):
        membership = get_membership(request.user, org_id)
        if membership is None:
            return Response({'detail': 'Not a member.'}, status=status.HTTP_403_FORBIDDEN)

        organization = get_object_or_404(Organization, pk=org_id)
        subscription, _ = Subscription.objects.get_or_create(organization=organization)
        limits = PLAN_LIMITS[subscription.plan]
        return Response({
            'plan': subscription.plan,
            'role': membership.role,
            'projects': {'used': organization.projects.count(), 'limit': limits['projects']},
            'members': {'used': organization.memberships.count(), 'limit': limits['members']},
        })