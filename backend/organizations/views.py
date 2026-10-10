from rest_framework import generics, permissions

from .models import Organization, Membership
from .permissions import IsOrgAdminOrOwner
from .serializers import OrganizationSerializer, MembershipSerializer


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