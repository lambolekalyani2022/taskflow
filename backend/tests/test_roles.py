import pytest
from rest_framework.test import APIClient

from accounts.models import User
from organizations.models import Organization, Membership
from projects.models import Project


def make_user(email):
    return User.objects.create_user(
        email=email, username=email.split('@')[0], password='Test@12345'
    )


def client_for(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def team(db):
    owner = make_user('owner@x.com')
    member = make_user('member@x.com')
    viewer = make_user('viewer@x.com')
    org = Organization.objects.create(name='X Corp', created_by=owner)
    Membership.objects.create(user=owner, organization=org, role='owner')
    Membership.objects.create(user=member, organization=org, role='member')
    Membership.objects.create(user=viewer, organization=org, role='viewer')
    project = Project.objects.create(organization=org, name='P', created_by=owner)
    return {'owner': owner, 'member': member, 'viewer': viewer, 'org': org, 'project': project}


def test_member_cannot_create_project(team):
    url = f"/api/organizations/{team['org'].id}/projects/"
    response = client_for(team['member']).post(url, {'name': 'New'}, format='json')
    assert response.status_code == 403


def test_owner_can_create_project(team):
    url = f"/api/organizations/{team['org'].id}/projects/"
    response = client_for(team['owner']).post(url, {'name': 'New'}, format='json')
    assert response.status_code == 201


def test_member_can_create_task(team):
    url = f"/api/organizations/{team['org'].id}/projects/{team['project'].id}/tasks/"
    response = client_for(team['member']).post(url, {'title': 'T'}, format='json')
    assert response.status_code == 201


def test_viewer_cannot_create_task(team):
    url = f"/api/organizations/{team['org'].id}/projects/{team['project'].id}/tasks/"
    response = client_for(team['viewer']).post(url, {'title': 'T'}, format='json')
    assert response.status_code == 403


def test_viewer_can_read_tasks(team):
    url = f"/api/organizations/{team['org'].id}/projects/{team['project'].id}/tasks/"
    response = client_for(team['viewer']).get(url)
    assert response.status_code == 200


def test_member_cannot_view_member_list(team):
    url = f"/api/organizations/{team['org'].id}/members/"
    response = client_for(team['member']).get(url)
    assert response.status_code == 403