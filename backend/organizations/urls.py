from django.urls import path

from .views import OrganizationListCreateView, MemberListView

urlpatterns = [
    path('', OrganizationListCreateView.as_view(), name='organization-list-create'),
    path('<int:org_id>/members/', MemberListView.as_view(), name='member-list'),
]

