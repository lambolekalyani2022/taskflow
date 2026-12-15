from django.db import transaction
from rest_framework import serializers

from .models import Organization, Membership, Invitation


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
    user_id = serializers.IntegerField(source='user.id', read_only=True)

    class Meta:
        model = Membership
        fields = ['id', 'user_id', 'email', 'first_name', 'last_name', 'role', 'joined_at']
        
class InvitationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invitation
        fields = ['id', 'email', 'role', 'created_at', 'expires_at', 'accepted']
        read_only_fields = ['created_at', 'expires_at', 'accepted']

    def validate_role(self, value):
        # nobody can be invited as an owner
        if value == Membership.Role.OWNER:
            raise serializers.ValidationError("You cannot invite someone as an owner.")
        return value

    def validate_email(self, value):
        return value.lower()

    def validate(self, data):
        org_id = self.context['view'].kwargs['org_id']
        email = data['email']

        if Membership.objects.filter(organization_id=org_id, user__email__iexact=email).exists():
            raise serializers.ValidationError("This person is already a member.")

        if Invitation.objects.filter(
            organization_id=org_id, email=email, accepted=False
        ).exists():
            raise serializers.ValidationError("A pending invitation already exists for this email.")

        return data
class AcceptInvitationSerializer(serializers.Serializer):
    token = serializers.UUIDField()
    
class MyInvitationSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    invited_by_email = serializers.EmailField(source='invited_by.email', read_only=True)

    class Meta:
        model = Invitation
        fields = ['id', 'organization_name', 'invited_by_email', 'role', 'token', 'created_at', 'expires_at']