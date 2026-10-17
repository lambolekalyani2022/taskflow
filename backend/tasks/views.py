from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions

from organizations.permissions import IsOrgMemberCanWrite
from projects.models import Project
from .models import Task
from .serializers import TaskSerializer


class TaskListCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMemberCanWrite]

    def get_queryset(self):
        # filter by project AND organization, so other companies' tasks never appear
        return Task.objects.filter(
            project_id=self.kwargs['project_id'],
            project__organization_id=self.kwargs['org_id'],
        )

    def perform_create(self, serializer):
        project = get_object_or_404(
            Project,
            pk=self.kwargs['project_id'],
            organization_id=self.kwargs['org_id'],
        )
        serializer.save(project=project, created_by=self.request.user)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMemberCanWrite]

    def get_queryset(self):
        return Task.objects.filter(
            project_id=self.kwargs['project_id'],
            project__organization_id=self.kwargs['org_id'],
        )