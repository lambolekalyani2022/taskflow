from django.urls import path

from .views import (
    OrganizationListCreateView,
    MemberListView,
    InvitationListCreateView,
    AcceptInvitationView,
    AssigneeListView,
)

urlpatterns = [
    path('', OrganizationListCreateView.as_view(), name='organization-list-create'),
    path('invitations/accept/', AcceptInvitationView.as_view(), name='invitation-accept'),
    path('<int:org_id>/members/', MemberListView.as_view(), name='member-list'),
    path('<int:org_id>/invitations/', InvitationListCreateView.as_view(), name='invitation-list-create'),
    path('<int:org_id>/people/', AssigneeListView.as_view(), name='people-list'),
]