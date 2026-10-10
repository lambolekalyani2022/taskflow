from django.db import transaction
from rest_framework import serializers

from .models import Organization, Membership


class OrganizationSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = ['id', 'name', 'slug', 'created_at', 'role']
        read_only_fields = ['slug', 'created_at']

    def get_role(self, obj):
        # the role of the user making the request inside this organization
        user = self.context['request'].user
        membership = obj.memberships.filter(user=user).first()
        return membership.role if membership else None

    def create(self, validated_data):
        user = self.context['request'].user
        with transaction.atomic():
            organization = Organization.objects.create(created_by=user, **validated_data)
            Membership.objects.create(
                user=user,
                organization=organization,
                role=Membership.Role.OWNER,
            )
        return organization

class MembershipSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)

    class Meta:
        model = Membership
        fields = ['id', 'email', 'first_name', 'last_name', 'role', 'joined_at']