from rest_framework import generics, permissions

from organizations.permissions import IsOrgMember
from .models import Activity
from .serializers import ActivitySerializer


class ActivityListView(generics.ListAPIView):
    serializer_class = ActivitySerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMember]

    def get_queryset(self):
        return Activity.objects.filter(
            organization_id=self.kwargs['org_id']
        ).select_related('actor')[:50]