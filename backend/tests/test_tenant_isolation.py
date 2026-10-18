import pytest
from rest_framework.test import APIClient

from accounts.models import User
from organizations.models import Organization, Membership
from projects.models import Project
from tasks.models import Task


def make_user(email):
    return User.objects.create_user(
        email=email, username=email.split('@')[0], password='Test@12345'
    )


def make_org(name, owner):
    org = Organization.objects.create(name=name, created_by=owner)
    Membership.objects.create(user=owner, organization=org, role=Membership.Role.OWNER)
    return org


def client_for(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def setup(db):
    alice = make_user('alice@a.com')
    bob = make_user('bob@b.com')
    org_a = make_org('Company A', alice)
    org_b = make_org('Company B', bob)
    project_a = Project.objects.create(organization=org_a, name='A Secret', created_by=alice)
    task_a = Task.objects.create(project=project_a, title='A Task', created_by=alice)
    return {
        'alice': alice, 'bob': bob,
        'org_a': org_a, 'org_b': org_b,
        'project_a': project_a, 'task_a': task_a,
    }


def test_user_only_sees_own_organizations(setup):
    response = client_for(setup['bob']).get('/api/organizations/')
    assert response.status_code == 200
    names = [org['name'] for org in response.json()]
    assert names == ['Company B']


def test_other_org_cannot_list_projects(setup):
    url = f"/api/organizations/{setup['org_a'].id}/projects/"
    response = client_for(setup['bob']).get(url)
    assert response.status_code == 403


def test_other_org_cannot_read_tasks(setup):
    url = (
        f"/api/organizations/{setup['org_a'].id}"
        f"/projects/{setup['project_a'].id}/tasks/"
    )
    response = client_for(setup['bob']).get(url)
    assert response.status_code == 403


def test_other_org_cannot_list_members(setup):
    url = f"/api/organizations/{setup['org_a'].id}/members/"
    response = client_for(setup['bob']).get(url)
    assert response.status_code == 403


def test_other_org_cannot_read_activity(setup):
    url = f"/api/organizations/{setup['org_a'].id}/activity/"
    response = client_for(setup['bob']).get(url)
    assert response.status_code == 403


def test_cannot_reach_project_through_wrong_org(setup):
    # Bob is a real member of org B, but asks for org A's project via org B's URL
    url = f"/api/organizations/{setup['org_b'].id}/projects/{setup['project_a'].id}/"
    response = client_for(setup['bob']).get(url)
    assert response.status_code == 404


def test_cannot_assign_task_to_outsider(setup):
    url = (
        f"/api/organizations/{setup['org_a'].id}"
        f"/projects/{setup['project_a'].id}/tasks/"
    )
    response = client_for(setup['alice']).post(
        url, {'title': 'Bad', 'assignee': setup['bob'].id}, format='json'
    )
    assert response.status_code == 400


def test_unauthenticated_request_is_rejected(setup):
    response = APIClient().get(f"/api/organizations/{setup['org_a'].id}/projects/")
    assert response.status_code == 401