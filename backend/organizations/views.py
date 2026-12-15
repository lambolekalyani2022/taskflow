from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from billing.limits import check_limit
from .tasks import send_invitation_email
from django.db.models import Q

from .models import Organization, Membership, Invitation
from .permissions import IsOrgAdminOrOwner, IsOrgMember
from .serializers import (
    OrganizationSerializer,
    MembershipSerializer,
    InvitationSerializer,
    AcceptInvitationSerializer,
    MyInvitationSerializer,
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
        check_limit(
            organization,
            'members',
            organization.memberships.count()
            + organization.invitations.filter(accepted=False).count(),
        )
        invitation = serializer.save(
            organization=organization,
            invited_by=self.request.user,
        )
        # run after the database transaction is saved, so the worker can find the row
        transaction.on_commit(lambda: send_invitation_email.delay(invitation.id))
        
class AcceptInvitationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = AcceptInvitationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token = serializer.validated_data['token']

        try:
            invitation = Invitation.objects.select_related('organization').get(token=token)
        except Invitation.DoesNotExist:
            return Response({'detail': 'Invalid invitation.'}, status=status.HTTP_404_NOT_FOUND)

        if invitation.accepted:
            return Response({'detail': 'This invitation was already used.'}, status=status.HTTP_400_BAD_REQUEST)

        if invitation.expires_at < timezone.now():
            return Response({'detail': 'This invitation has expired.'}, status=status.HTTP_400_BAD_REQUEST)

        if invitation.email.lower() != request.user.email.lower():
            return Response(
                {'detail': 'This invitation was sent to a different email address.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        with transaction.atomic():
            Membership.objects.get_or_create(
                user=request.user,
                organization=invitation.organization,
                defaults={'role': invitation.role},
            )
            invitation.accepted = True
            invitation.save()

        return Response(
            {'detail': f'You joined {invitation.organization.name} as {invitation.role}.'},
            status=status.HTTP_200_OK,
        )

class AssigneeListView(generics.ListAPIView):
    serializer_class = MembershipSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]

    def get_queryset(self):
        return Membership.objects.filter(
            organization_id=self.kwargs['org_id']
        ).select_related('user')
        
class MyInvitationListView(generics.ListAPIView):
    serializer_class = MyInvitationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Invitation.objects.filter(
            email__iexact=self.request.user.email,
            accepted=False,
            expires_at__gt=timezone.now(),
        ).select_related('organization', 'invited_by')


class RejectInvitationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            invitation = Invitation.objects.get(
                pk=pk,
                email__iexact=request.user.email,
                accepted=False,
            )
        except Invitation.DoesNotExist:
            return Response({'detail': 'Invalid invitation.'}, status=status.HTTP_404_NOT_FOUND)
        invitation.delete()
        return Response({'detail': 'Invitation rejected.'})