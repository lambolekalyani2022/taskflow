from rest_framework import serializers

from organizations.models import Membership
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status',
            'assignee', 'due_date', 'created_by', 'created_at', 'updated_at',
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']

    def validate_assignee(self, value):
        # a task can only be assigned to someone inside the same organization
        if value is None:
            return value
        org_id = self.context['view'].kwargs['org_id']
        if not Membership.objects.filter(user=value, organization_id=org_id).exists():
            raise serializers.ValidationError("This user is not a member of the organization.")
        return value