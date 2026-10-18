from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions

from organizations.permissions import IsOrgMemberCanWrite
from tasks.models import Task
from .models import Comment
from .serializers import CommentSerializer
from activity.utils import log_activity


class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated, IsOrgMemberCanWrite]

    def get_queryset(self):
        return Comment.objects.filter(
            task_id=self.kwargs['task_id'],
            task__project_id=self.kwargs['project_id'],
            task__project__organization_id=self.kwargs['org_id'],
        ).select_related('author')

    def perform_create(self, serializer):
        task = get_object_or_404(
            Task,
            pk=self.kwargs['task_id'],
            project_id=self.kwargs['project_id'],
            project__organization_id=self.kwargs['org_id'],
        )
        serializer.save(task=task, author=self.request.user)
        log_activity(
            task.project.organization,
            self.request.user,
            f"{self.request.user.email} commented on task '{task.title}'",
        )