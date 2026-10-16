from rest_framework import generics, permissions

from organizations.models import Organization
from organizations.permissions import IsOrgAdminOrReadOnlyMember
from .models import Project
from .serializers import ProjectSerializer


class ProjectListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgAdminOrReadOnlyMember]

    def get_queryset(self):
        return Project.objects.filter(organization_id=self.kwargs['org_id'])

    def perform_create(self, serializer):
        organization = Organization.objects.get(pk=self.kwargs['org_id'])
        serializer.save(organization=organization, created_by=self.request.user)


class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgAdminOrReadOnlyMember]

    def get_queryset(self):
        # filtering by org_id means a project from another org returns 404
        return Project.objects.filter(organization_id=self.kwargs['org_id'])