from rest_framework import generics, permissions

from organizations.models import Organization
from organizations.permissions import IsOrgAdminOrReadOnlyMember
from .models import Project
from .serializers import ProjectSerializer
from activity.utils import log_activity
from billing.limits import check_limit


class ProjectListCreateView(generics.ListCreateAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgAdminOrReadOnlyMember]

    def get_queryset(self):
        return Project.objects.filter(organization_id=self.kwargs['org_id'])

    def perform_create(self, serializer):
        organization = Organization.objects.get(pk=self.kwargs['org_id'])
        check_limit(organization, 'projects', organization.projects.count())
        project = serializer.save(organization=organization, created_by=self.request.user)
        log_activity(
            organization,
            self.request.user,
            f"{self.request.user.email} created project '{project.name}'",
        )


class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgAdminOrReadOnlyMember]

    def get_queryset(self):
        # filtering by org_id means a project from another org returns 404
        return Project.objects.filter(organization_id=self.kwargs['org_id'])