from rest_framework import permissions

from .models import Membership


def get_membership(user, organization_id):
    """Return the user's membership in an organization, or None."""
    return Membership.objects.filter(
        user=user,
        organization_id=organization_id,
    ).first()


class IsOrgMember(permissions.BasePermission):
    """Any member of the organization, whatever their role."""

    def has_permission(self, request, view):
        membership = get_membership(request.user, view.kwargs['org_id'])
        return membership is not None


class IsOrgAdminOrOwner(permissions.BasePermission):
    """Only Owners and Admins of the organization."""

    def has_permission(self, request, view):
        membership = get_membership(request.user, view.kwargs['org_id'])
        if membership is None:
            return False
        return membership.role in (Membership.Role.OWNER, Membership.Role.ADMIN)
    
class IsOrgAdminOrReadOnlyMember(permissions.BasePermission):
    """Any member can read. Only Owners and Admins can write."""

    def has_permission(self, request, view):
        membership = get_membership(request.user, view.kwargs['org_id'])
        if membership is None:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return membership.role in (Membership.Role.OWNER, Membership.Role.ADMIN)
class IsOrgMemberCanWrite(permissions.BasePermission):
    """Everyone in the organization can read. Viewers cannot write."""

    def has_permission(self, request, view):
        membership = get_membership(request.user, view.kwargs['org_id'])
        if membership is None:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return membership.role != Membership.Role.VIEWER