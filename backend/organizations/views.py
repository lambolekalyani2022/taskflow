from django.conf import settings
from django.core.mail import send_mail
from rest_framework import generics, permissions

from .models import Organization, Membership, Invitation
from .permissions import IsOrgAdminOrOwner
from .serializers import (
    OrganizationSerializer,
    MembershipSerializer,
    InvitationSerializer,
)


class OrganizationListCreateView(generics.ListCreateAPIView):
    serializer_class = OrganizationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # only organizations the current user belongs to
        return Organization.objects.filter(memberships__user=self.request.user)


class MemberListView(generics.ListAPIView):
    serializer_class = MembershipSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgAdminOrOwner]

    def get_queryset(self):
        # members of the organization named in the URL
        return Membership.objects.filter(
            organization_id=self.kwargs['org_id']
        ).select_related('user')


class InvitationListCreateView(generics.ListCreateAPIView):
    serializer_class = InvitationSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgAdminOrOwner]

    def get_queryset(self):
        return Invitation.objects.filter(organization_id=self.kwargs['org_id'])

    def perform_create(self, serializer):
        organization = Organization.objects.get(pk=self.kwargs['org_id'])
        invitation = serializer.save(
            organization=organization,
            invited_by=self.request.user,
        )

        link = f"{settings.FRONTEND_URL}/accept-invite/{invitation.token}"
        send_mail(
            subject=f"You're invited to join {organization.name} on TaskFlow",
            message=(
                f"{self.request.user.email} invited you to join "
                f"{organization.name} as {invitation.role}.\n\n"
                f"Accept the invitation: {link}\n\n"
                f"This link expires in 7 days."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[invitation.email],
        )