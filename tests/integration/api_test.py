# -*- coding: utf-8 -*-
from django.utils.encoding import force_str

from datetime import datetime, timedelta
import json
import pytest
from django.urls import reverse

from nav.django.forms import MAX_ALIAS_LENGTH
from nav.models.event import AlertHistory
from nav.models.fields import INFINITY
from nav.web.api.v1.views import get_endpoints
from nav.models.oui import OUI
from nav.models.manage import (
    GwPortPrefix,
    Interface,
    NetboxEntity,
    NetboxGroup,
    Prefix,
    Room,
    Vlan,
)
from nav.models.msgmaint import MaintenanceComponent, MaintenanceTask
from nav.models.profiles import Account
from nav.models.service import Service


ENDPOINTS = {name: force_str(url) for name, url in get_endpoints().items()}


# Data for writable endpoints

TEST_DATA = {
    'account': {'login': 'testuser', 'name': 'Test User', 'accountgroups': [2, 3]},
    'location': {
        'id': 'Kulsås',
        'data': {'a': 'b'},
        'parent': 'mylocation',
        'description': 'ÆØÅ descr',
        'aliases': ['localias1', 'localias2'],
    },
    'netbox': {
        "ip": "158.38.152.169",
        "roomid": "myroom",
        "organizationid": "myorg",
        "categoryid": "SW",
        "snmp_version": 2,
    },
    'room': {
        'id': 'blapp',
        'location': 'mylocation',
        'description': 'ÅÆØ descr',
        'aliases': ['roomalias1', 'roomalias2'],
    },
    'organization': {
        'id': 'testorg',
        'description': 'Test Organization',
    },
    'vlan': {
        'net_type': 'scope',
    },
    'prefix': {'net_address': '158.38.240.0/25'},
}


# Generic tests


@pytest.mark.parametrize("url", ENDPOINTS.values())
def test_forbidden_endpoints(db, api_client, url):
    response = api_client.get(url)
    if url == ENDPOINTS['jwt_refresh']:
        # JWT refresh endpoint only accepts POST requests
        assert response.status_code == 405
    else:
        assert response.status_code == 403


@pytest.mark.parametrize("name, url", ENDPOINTS.items())
def test_allowed_endpoints(db, api_client, token, serializer_models, name, url):
    create_token_endpoint(token, name)
    if name in ['arp', 'cam']:
        # ARP and CAM wants filters
        response = api_client.get("{}?active=1".format(url))
    else:
        response = api_client.get(url)
    if name == 'jwt_refresh':
        # JWT refresh endpoint only accepts POST requests
        assert response.status_code == 405
    else:
        assert response.status_code == 200


def test_unauthenticated_user_can_access_api_root(db):
    from rest_framework.test import APIClient

    client = APIClient()

    url = reverse("api:1:root")

    response = client.get(url)
    assert response.status_code == 200


@pytest.mark.parametrize("name", ["api:schema", "api:swagger-ui", "api:redoc"])
def test_when_requesting_openapi_endpoints_then_it_should_return_200(db, name):
    from rest_framework.test import APIClient

    client = APIClient()
    response = client.get(reverse(name))
    assert response.status_code == 200


def test_when_generating_schema_then_it_should_contain_versioned_paths_only(db):
    import yaml
    from rest_framework.test import APIClient

    client = APIClient()
    response = client.get(reverse("api:schema"))
    assert response.status_code == 200

    schema = yaml.safe_load(response.content)
    assert schema["openapi"].startswith("3")
    paths = schema["paths"]
    # Versioned endpoints are kept by the public_schema_filter hook
    assert "/api/1/netbox/" in paths
    assert "/api/1/cam/" in paths
    # The unversioned double-mount must be filtered out
    assert "/api/netbox/" not in paths


@pytest.mark.parametrize(
    "endpoint", ['account', 'location', 'organization', 'room', 'vlan']
)
def test_delete(db, api_client, token, endpoint):
    create_token_endpoint(token, endpoint)
    response_create = create(api_client, endpoint, TEST_DATA.get(endpoint))
    res = json.loads(response_create.content.decode('utf-8'))
    response_delete = delete(api_client, endpoint, res.get('id'))
    response_get = get(api_client, endpoint, res.get('id'))

    assert response_delete.status_code == 204
    assert response_get.status_code == 404


@pytest.mark.parametrize(
    "endpoint", ['account', 'netbox', 'location', 'organization', 'room', 'vlan']
)
def test_create(db, api_client, token, endpoint):
    create_token_endpoint(token, endpoint)
    response = create(api_client, endpoint, TEST_DATA.get(endpoint))

    assert response.status_code == 201


def test_page_size(db, api_client, token):
    endpoint = 'room'
    create_token_endpoint(token, endpoint)
    create(api_client, endpoint, {'id': 'blapp1', 'location': 'mylocation'})
    create(api_client, endpoint, {'id': 'blapp2', 'location': 'mylocation'})
    response = api_client.get('/api/1/room/?page_size=1')

    assert len(response.data.get('results')) == 1


def test_ordering_should_not_crash(db, api_client, token):
    endpoint = 'room'
    create_token_endpoint(token, endpoint)
    response = api_client.get('/api/1/room/?ordering=whatever')

    assert response.status_code == 200


@pytest.mark.parametrize("name, url", ENDPOINTS.items())
def test_when_default_user_has_password_set_then_can_access_api(
    db, api_client, token, serializer_models, name, url
):
    """
    It was possible using the navuser script to set a password for the default account
    which lead to the default user not being able to access the API

    By changing to using the `is_active` flag in
    https://github.com/Uninett/nav/pull/4023 this was fixed

    This has been fixed in https://github.com/Uninett/nav/pull/4033
    This issue is described in https://github.com/Uninett/nav/issues/3964
    """
    default_user = Account.objects.get(pk=Account.DEFAULT_ACCOUNT)
    default_user.set_password("test")
    default_user.save()

    create_token_endpoint(token, name)
    if name in ['arp', 'cam']:
        # ARP and CAM wants filters
        response = api_client.get("{}?active=1".format(url))
    else:
        response = api_client.get(url)
    if name == 'jwt_refresh':
        # JWT refresh endpoint only accepts POST requests
        assert response.status_code == 405
    else:
        assert response.status_code == 200


# Account specific tests


def test_update_org_on_account(db, api_client, token):
    endpoint = 'account'
    create_token_endpoint(token, endpoint)
    data = {"organizations": ["myorg"]}
    response = update(api_client, endpoint, 1, data)

    assert response.status_code == 200

    data = {"organizations": []}
    response = update(api_client, endpoint, 1, data)

    assert response.status_code == 200


def test_update_group_on_org(db, api_client, token):
    endpoint = 'account'
    create_token_endpoint(token, endpoint)
    # Only admin group
    data = {"accountgroups": [1]}
    response = update(api_client, endpoint, 1, data)

    assert response.status_code == 200


def test_when_preferences_are_sent_then_account_update_should_leave_them_unchanged(  # noqa: E501
    db, api_client, token
):
    endpoint = 'account'
    create_token_endpoint(token, endpoint)
    preferences_before = dict(Account.objects.get(pk=1).preferences)
    data = {"preferences": {Account.PREFERENCE_KEY_STATUS: "planted"}}
    response = update(api_client, endpoint, 1, data)

    assert response.status_code == 200
    assert Account.objects.get(pk=1).preferences == preferences_before


# Netbox specific tests


def test_filter_netbox_by_invalid_ip(db, api_client, token):
    create_token_endpoint(token, 'netbox')
    response = api_client.get('{}?ip=10'.format(ENDPOINTS['netbox']))

    assert response.status_code == 200


def test_filter_netbox_by_invalid_ip_that_cannot_be_converted_throws_error(
    db, api_client, token
):
    create_token_endpoint(token, 'netbox')
    response = api_client.get('{}?ip=x'.format(ENDPOINTS['netbox']))

    assert response.status_code == 400


def test_update_netbox(db, api_client, token):
    endpoint = 'netbox'
    create_token_endpoint(token, endpoint)
    response_create = create(api_client, endpoint, TEST_DATA.get(endpoint))
    res = json.loads(response_create.content.decode('utf-8'))
    data = {'categoryid': 'GW'}
    response_update = update(api_client, endpoint, res['id'], data)

    assert response_update.status_code == 200


def test_delete_netbox(db, api_client, token):
    endpoint = 'netbox'
    create_token_endpoint(token, endpoint)
    response_create = create(api_client, endpoint, TEST_DATA.get(endpoint))
    json_create = json.loads(response_create.content.decode('utf-8'))
    response_delete = delete(api_client, endpoint, json_create['id'])
    response_get = get(api_client, endpoint, json_create['id'])
    json_get = json.loads(response_get.content.decode('utf-8'))

    assert response_delete.status_code == 204
    assert json_get['deleted_at'] is not None


# Room specific tests


def test_get_wrong_room(db, api_client, token):
    create_token_endpoint(token, 'room')
    response = api_client.get('{}blapp/'.format(ENDPOINTS['room']))

    assert response.status_code == 404


def test_get_new_room(db, api_client, token):
    endpoint = 'room'
    create_token_endpoint(token, endpoint)
    create(api_client, endpoint, TEST_DATA.get(endpoint))
    response = api_client.get('/api/1/room/blapp/')

    assert response.status_code == 200


def test_when_room_has_dot_in_id_the_api_should_still_find_it(db, api_client, token):
    create_token_endpoint(token, "room")

    room = Room(id="foo.bar", location_id="mylocation")
    room.save()

    response = api_client.get(f"/api/1/room/{room.id}/")

    assert response.status_code == 200


def test_when_location_has_dot_in_id_the_api_should_still_find_it(
    db, api_client, token
):
    create_token_endpoint(token, "location")
    from nav.models.manage import Location

    location = Location(id="foo.bar")
    location.save()

    response = api_client.get(f"/api/1/location/{location.id}/")

    assert response.status_code == 200


def test_patch_room_not_found(db, api_client, token):
    create_token_endpoint(token, 'room')
    data = {'location': 'mylocation'}
    response = api_client.patch('/api/1/room/blapp/', data, format='json')

    assert response.status_code == 404


def test_patch_room_wrong_location(db, api_client, token):
    endpoint = 'room'
    create_token_endpoint(token, endpoint)
    create(api_client, endpoint, TEST_DATA.get(endpoint))
    data = {'location': 'mylocatio'}
    response = api_client.patch('/api/1/room/blapp/', data, format='json')

    assert response.status_code == 400


def test_patch_room(db, api_client, token):
    endpoint = 'room'
    create_token_endpoint(token, 'room')
    create(api_client, endpoint, TEST_DATA.get(endpoint))
    data = {'location': 'mylocation'}
    response = api_client.patch('/api/1/room/blapp/', data, format='json')

    assert response.status_code == 200


@pytest.mark.parametrize("endpoint", ['room', 'location'])
def test_patch_alias(db, api_client, token, endpoint):
    create_token_endpoint(token, endpoint)
    create(api_client, endpoint, TEST_DATA.get(endpoint))

    object_id = TEST_DATA[endpoint]['id']

    new_aliases = ['newalias1', 'newalias2']
    response = api_client.patch(
        f'/api/1/{endpoint}/{object_id}/',
        {'aliases': new_aliases},
        format='json',
    )

    assert response.status_code == 200

    data = json.loads(response.content.decode('utf-8'))
    assert data.get('aliases') == new_aliases


@pytest.mark.parametrize("endpoint", ['room', 'location'])
def test_patch_alias_with_pipe(db, api_client, token, endpoint):
    create_token_endpoint(token, endpoint)
    create(api_client, endpoint, TEST_DATA.get(endpoint))

    object_id = TEST_DATA[endpoint]['id']

    new_aliases = ['aliaswithpipe|']
    response = api_client.patch(
        f'/api/1/{endpoint}/{object_id}/',
        {'aliases': new_aliases},
        format='json',
    )

    assert response.status_code == 400


@pytest.mark.parametrize("endpoint", ['room', 'location'])
def test_patch_alias_too_long(db, api_client, token, endpoint):
    create_token_endpoint(token, endpoint)
    create(api_client, endpoint, TEST_DATA.get(endpoint))

    object_id = TEST_DATA[endpoint]['id']

    new_aliases = ['a' * (MAX_ALIAS_LENGTH + 1)]
    response = api_client.patch(
        f'/api/1/{endpoint}/{object_id}/',
        {'aliases': new_aliases},
        format='json',
    )

    assert response.status_code == 400


def test_delete_room_wrong_room(db, api_client, token):
    endpoint = 'room'
    create_token_endpoint(token, 'room')
    create(api_client, endpoint, TEST_DATA.get(endpoint))
    response = api_client.delete('/api/1/room/blap/')

    assert response.status_code == 404


@pytest.mark.parametrize("endpoint", ['room', 'location'])
def test_when_filtering_by_alias_then_it_should_return_matching_results(
    db, api_client, token, endpoint
):
    create_token_endpoint(token, endpoint)

    create(api_client, endpoint, TEST_DATA.get(endpoint))

    other_object_data = TEST_DATA.get(endpoint).copy()
    other_object_data['id'] = 'otherid'
    other_object_data.pop('aliases')

    create(api_client, endpoint, other_object_data)

    object_id = TEST_DATA[endpoint]['id']
    alias = TEST_DATA[endpoint]['aliases'][0]

    response = api_client.get(f"{ENDPOINTS[endpoint]}?alias={alias}")

    assert response.status_code == 200

    ids = [obj['id'] for obj in response.data['results']]
    assert object_id in ids
    assert 'otherid' not in ids


@pytest.mark.parametrize("endpoint", ['room', 'location'])
def test_when_filtering_by_id_then_it_should_return_matching_results(
    db, api_client, token, endpoint
):
    create_token_endpoint(token, endpoint)

    create(api_client, endpoint, TEST_DATA.get(endpoint))

    other_object_data = TEST_DATA.get(endpoint).copy()
    other_object_data['id'] = 'otherid'

    create(api_client, endpoint, other_object_data)

    object_id = TEST_DATA[endpoint]['id']

    response = api_client.get(f"{ENDPOINTS[endpoint]}?id={object_id}")

    assert response.status_code == 200

    ids = [obj['id'] for obj in response.data['results']]
    assert object_id in ids
    assert 'otherid' not in ids


@pytest.mark.parametrize("endpoint", ['room', 'location'])
def test_when_filtering_by_description_then_it_should_return_matching_results(
    db, api_client, token, endpoint
):
    create_token_endpoint(token, endpoint)

    create(api_client, endpoint, TEST_DATA.get(endpoint))

    other_object_data = TEST_DATA.get(endpoint).copy()
    other_object_data['id'] = 'otherid'
    other_object_data['description'] = 'some non-matching description'

    create(api_client, endpoint, other_object_data)

    object_id = TEST_DATA[endpoint]['id']
    description = TEST_DATA[endpoint]['description']

    response = api_client.get(f"{ENDPOINTS[endpoint]}?description={description}")

    assert response.status_code == 200

    ids = [obj['id'] for obj in response.data['results']]
    assert object_id in ids
    assert 'otherid' not in ids


@pytest.mark.parametrize("endpoint", ['room', 'location'])
def test_when_searching_by_alias_then_it_should_return_matching_results(
    db, api_client, token, endpoint
):
    create_token_endpoint(token, endpoint)

    create(api_client, endpoint, TEST_DATA.get(endpoint))

    other_object_data = TEST_DATA.get(endpoint).copy()
    other_object_data['id'] = 'otherid'
    other_object_data.pop('aliases')

    create(api_client, endpoint, other_object_data)

    object_id = TEST_DATA[endpoint]['id']
    alias = TEST_DATA[endpoint]['aliases'][0]

    response = api_client.get(f"{ENDPOINTS[endpoint]}?search={alias}")

    assert response.status_code == 200

    ids = [obj['id'] for obj in response.data['results']]
    assert object_id in ids
    assert 'otherid' not in ids


@pytest.mark.parametrize("endpoint", ['room', 'location'])
def test_when_searching_by_description_then_it_should_return_matching_results(
    db, api_client, token, endpoint
):
    create_token_endpoint(token, endpoint)

    create(api_client, endpoint, TEST_DATA.get(endpoint))

    other_object_data = TEST_DATA.get(endpoint).copy()
    other_object_data['id'] = 'otherid'
    other_object_data['description'] = 'some non-matching description'

    create(api_client, endpoint, other_object_data)

    object_id = TEST_DATA[endpoint]['id']
    description = TEST_DATA[endpoint]['description']

    response = api_client.get(f"{ENDPOINTS[endpoint]}?search={description}")

    assert response.status_code == 200

    ids = [obj['id'] for obj in response.data['results']]
    assert object_id in ids
    assert 'otherid' not in ids


@pytest.mark.parametrize(
    "filter_param,alias_type,object_id",
    [
        ('room_alias', 'room', 'bø-123'),
        ('room_location_alias', 'location', 'bø'),
    ],
)
def test_when_filtering_netbox_by_alias_then_it_should_return_matching_results(
    db, api_client, token, alias_filter_models, filter_param, alias_type, object_id
):
    # test-gsw.example.org is in room bø-123 (location bø) per test-data.sql
    create_token_endpoint(token, alias_type)
    aliases = patch_object_with_aliases(api_client, token, alias_type, object_id)

    endpoint = 'netbox'
    create_token_endpoint(token, endpoint)
    response = api_client.get(f"{ENDPOINTS[endpoint]}?{filter_param}={aliases[0]}")

    assert response.status_code == 200

    sysnames = [r["sysname"] for r in response.data["results"]]
    assert "test-gsw.example.org" in sysnames
    assert 'test-gsw-2.example.org' not in sysnames


def test_when_searching_by_cabling_room_alias_then_it_should_return_matching_results(
    db, api_client, token, alias_filter_models
):
    endpoint = 'cabling'
    room_aliases = patch_object_with_aliases(api_client, token, 'room', 'myroom')
    create_token_endpoint(token, endpoint)

    response = api_client.get(f"{ENDPOINTS[endpoint]}?search={room_aliases[0]}")

    assert response.status_code == 200
    room_ids = [r["room"] for r in response.data["results"]]
    assert 'myroom' in room_ids
    assert 'anotherroom' not in room_ids


@pytest.mark.parametrize(
    "endpoint,filter_param, room_id_function",
    [
        ('patch', 'cabling_room_alias', lambda data: data["cabling"]["room"]["id"]),
        (
            'patch',
            'cabling_target_room_alias',
            lambda data: data["cabling"]["room"]["id"],
        ),
        ('cabling', 'room_alias', lambda data: data["room"]),
        ('cabling', 'target_room_alias', lambda data: data["room"]),
        ('rack', 'room_alias', lambda data: data["room"]),
    ],
)
def test_when_filtering_by_room_alias_then_it_should_return_matching_results(
    db, api_client, token, alias_filter_models, endpoint, filter_param, room_id_function
):
    room_aliases = patch_object_with_aliases(api_client, token, 'room', 'myroom')
    create_token_endpoint(token, endpoint)

    response = api_client.get(f"{ENDPOINTS[endpoint]}?{filter_param}={room_aliases[0]}")

    assert response.status_code == 200
    room_ids = [room_id_function(r) for r in response.data["results"]]
    assert 'myroom' in room_ids
    assert 'anotherroom' not in room_ids


class TestOrganizationViewSet:
    def test_when_organization_does_not_exist_then_give_404(
        self, db, api_client, token
    ):
        create_token_endpoint(token, 'organization')
        response = api_client.get('{}doesnotexist/'.format(ENDPOINTS['organization']))
        assert response.status_code == 404

    def test_when_organization_exists_then_it_should_be_retrievable(
        self, db, api_client, token
    ):
        create_token_endpoint(token, 'organization')
        create(api_client, 'organization', TEST_DATA['organization'])
        response = api_client.get(
            '{}{}/'.format(ENDPOINTS['organization'], TEST_DATA['organization']['id'])
        )
        assert response.status_code == 200

    def test_when_organization_has_dot_in_id_the_api_should_still_find_it(
        self, db, api_client, token
    ):
        from nav.models.manage import Organization

        create_token_endpoint(token, 'organization')
        org = Organization(id='foo.bar')
        org.save()
        response = api_client.get(f"/api/1/organization/{org.id}/")
        assert response.status_code == 200

    def test_when_patching_organization_then_it_should_return_200(
        self, db, api_client, token
    ):
        create_token_endpoint(token, 'organization')
        create(api_client, 'organization', TEST_DATA['organization'])
        response = api_client.patch(
            '{}{}/'.format(ENDPOINTS['organization'], TEST_DATA['organization']['id']),
            {'description': 'Updated description'},
            format='json',
        )
        assert response.status_code == 200

    def test_when_filtering_by_id_then_return_matching_results(
        self, db, api_client, token
    ):
        create_token_endpoint(token, 'organization')
        create(api_client, 'organization', TEST_DATA['organization'])
        create(api_client, 'organization', {'id': 'otherog', 'description': 'Other'})

        response = api_client.get(
            '{}?id={}'.format(
                ENDPOINTS['organization'], TEST_DATA['organization']['id']
            )
        )
        assert response.status_code == 200
        ids = [obj['id'] for obj in response.data['results']]
        assert TEST_DATA['organization']['id'] in ids
        assert 'otherog' not in ids

    def test_when_filtering_by_description_then_return_matching_results(
        self, db, api_client, token
    ):
        create_token_endpoint(token, 'organization')
        create(api_client, 'organization', TEST_DATA['organization'])
        create(api_client, 'organization', {'id': 'otherog', 'description': 'Other'})

        description = TEST_DATA['organization']['description']
        response = api_client.get(
            '{}?description={}'.format(ENDPOINTS['organization'], description)
        )
        assert response.status_code == 200
        ids = [obj['id'] for obj in response.data['results']]
        assert TEST_DATA['organization']['id'] in ids
        assert 'otherog' not in ids

    def test_when_searching_by_description_then_return_matching_results(
        self, db, api_client, token
    ):
        create_token_endpoint(token, 'organization')
        create(api_client, 'organization', TEST_DATA['organization'])
        create(api_client, 'organization', {'id': 'otherog', 'description': 'Other'})

        description = TEST_DATA['organization']['description']
        response = api_client.get(
            '{}?search={}'.format(ENDPOINTS['organization'], description)
        )
        assert response.status_code == 200
        ids = [obj['id'] for obj in response.data['results']]
        assert TEST_DATA['organization']['id'] in ids
        assert 'otherog' not in ids

    def test_when_filtering_by_parent_then_return_matching_results(
        self, db, api_client, token
    ):
        create_token_endpoint(token, 'organization')
        create(api_client, 'organization', TEST_DATA['organization'])
        create(
            api_client,
            'organization',
            {
                'id': 'childorg',
                'description': 'Child org',
                'parent': TEST_DATA['organization']['id'],
            },
        )
        create(api_client, 'organization', {'id': 'otherog', 'description': 'Other'})

        response = api_client.get(
            '{}?parent={}'.format(
                ENDPOINTS['organization'], TEST_DATA['organization']['id']
            )
        )
        assert response.status_code == 200
        ids = [obj['id'] for obj in response.data['results']]
        assert 'childorg' in ids
        assert 'otherog' not in ids


def test_validate_vlan(db, api_client, token):
    endpoint = 'vlan'
    create_token_endpoint(token, 'vlan')
    testdata = dict(TEST_DATA.get(endpoint))
    testdata.update({'net_type': 'core'})
    response = create(api_client, endpoint, testdata)

    assert response.status_code == 400


def prepare_prefix_test(db, api_client, token):
    token.endpoints = {'prefix': ENDPOINTS.get('prefix'), 'vlan': ENDPOINTS.get('vlan')}
    token.save()
    testdata = dict(TEST_DATA.get('prefix'))

    vlan_response = create(api_client, 'vlan', TEST_DATA.get('vlan'))
    vlan = json.loads(vlan_response.content.decode('utf-8'))
    testdata.update({'vlan': vlan.get('id')})
    return testdata


def test_create_prefix(db, api_client, token):
    endpoint = 'prefix'
    testdata = prepare_prefix_test(db, api_client, token)
    response = create(api_client, endpoint, testdata)

    assert response.status_code == 201


def test_create_prefix_with_usage(db, api_client, token, serializer_models):
    endpoint = 'prefix'
    testdata = prepare_prefix_test(db, api_client, token)
    testdata.update({'usages': ['ans']})

    response = create(api_client, endpoint, testdata)
    json_response = json.loads(response.content.decode('utf-8'))
    assert json_response.get('usages') == ['ans']


def test_update_prefix_remove_usage(db, api_client, token, serializer_models):
    endpoint = 'prefix'
    testdata = prepare_prefix_test(db, api_client, token)
    testdata.update({'usages': ['ans', 'student']})
    response = create(api_client, endpoint, testdata)
    prefix = json.loads(response.content.decode('utf-8'))

    testdata.update({'usages': ['ans']})
    response = update(api_client, endpoint, prefix.get('id'), testdata)
    json_response = json.loads(response.content.decode('utf-8'))
    assert json_response.get('usages') == ['ans']


# Alert specific tests


def test_nonexistent_alert_should_give_404(db, api_client, token):
    create_token_endpoint(token, 'alert')
    response = api_client.get('{}9999/'.format(ENDPOINTS['alert']))

    assert response.status_code == 404


def test_alert_should_be_visible_in_api(db, api_client, token, serializer_models):
    create_token_endpoint(token, 'alert')
    alert = AlertHistory.objects.filter(netbox__isnull=False)[0]
    response = api_client.get('{url}{id}/'.format(url=ENDPOINTS['alert'], id=alert.id))

    assert response.status_code == 200
    content = response.content.decode('utf-8')
    # Simple string tests, but they might just as well parse the JSON structure
    assert str(alert.id) in content
    assert str(alert.netbox.id) in content


# Interface specific tests


def test_interface_with_last_used_should_be_listable(
    db, api_client, token, serializer_models
):
    endpoint = 'interface'
    create_token_endpoint(token, endpoint)
    response = api_client.get('/api/1/interface/?last_used=on')

    assert response.status_code == 200


class TestVendorLookupGet:
    def test_if_vendor_is_found_it_should_include_vendor_in_response(
        self, db, api_client, vendor_endpoint, oui
    ):
        test_mac = 'aa:bb:cc:dd:ee:ff'
        response = api_client.get(f"{ENDPOINTS[vendor_endpoint]}?mac={test_mac}")
        assert response.status_code == 200
        assert response.data[test_mac] == oui.vendor

    def test_should_always_return_mac_with_correct_format(
        self, db, api_client, vendor_endpoint, oui
    ):
        test_mac = 'AA-BB-CC-DD-EE-FF'
        response = api_client.get(f"{ENDPOINTS[vendor_endpoint]}?mac={test_mac}")
        assert response.status_code == 200
        assert response.data['aa:bb:cc:dd:ee:ff'] == oui.vendor

    def test_if_vendor_is_not_found_it_should_return_empty_dict(
        self, db, api_client, vendor_endpoint
    ):
        test_mac = 'aa:bb:cc:dd:ee:ff'
        response = api_client.get(f"{ENDPOINTS[vendor_endpoint]}?mac={test_mac}")
        assert response.status_code == 200
        assert response.data == {}

    def test_if_mac_is_invalid_it_should_return_400(
        self, db, api_client, vendor_endpoint
    ):
        test_mac = 'invalidmac'
        response = api_client.get(f"{ENDPOINTS[vendor_endpoint]}?mac={test_mac}")
        assert response.status_code == 400

    def test_if_mac_is_not_provided_it_should_return_empty_dict(
        self, db, api_client, vendor_endpoint
    ):
        response = api_client.get(ENDPOINTS[vendor_endpoint])
        assert response.status_code == 200
        assert response.data == {}


class TestVendorLookupPost:
    def test_if_vendor_is_found_it_should_include_vendor_in_response(
        self, db, api_client, vendor_endpoint, oui
    ):
        test_mac = 'aa:bb:cc:dd:ee:ff'
        response = create(api_client, vendor_endpoint, [test_mac])
        assert response.status_code == 200
        assert response.data[test_mac] == oui.vendor

    def test_should_always_return_macs_with_correct_format(
        self, db, api_client, vendor_endpoint, oui
    ):
        test_mac = 'AA-BB-CC-DD-EE-FF'
        response = create(api_client, vendor_endpoint, [test_mac])
        assert response.status_code == 200
        assert response.data['aa:bb:cc:dd:ee:ff'] == oui.vendor

    def test_if_vendor_is_not_found_it_should_be_omitted_from_response(
        self, db, api_client, vendor_endpoint, oui
    ):
        test_mac = '11:22:33:44:55:66'
        response = create(api_client, vendor_endpoint, [test_mac])
        assert response.status_code == 200
        assert test_mac not in response.data

    def test_if_empty_list_is_provided_it_should_return_empty_dict(
        self, db, api_client, vendor_endpoint
    ):
        response = create(api_client, vendor_endpoint, [])
        assert response.status_code == 200
        assert response.data == {}

    def test_if_mac_is_invalid_it_should_return_400(
        self, db, api_client, vendor_endpoint
    ):
        response = create(api_client, vendor_endpoint, ["invalidmac"])
        assert response.status_code == 400


class TestNetboxEntityViewSet:
    def test_should_return_list_of_entities(
        self, db, api_client, netboxentity_endpoint, netboxentity
    ):
        endpoint = netboxentity_endpoint
        response = get(api_client, endpoint)
        assert response.status_code == 200
        assert response.data['results'][0]['id'] == netboxentity.id

    def test_should_get_correct_entity_when_accessing_with_id(
        self, db, api_client, netboxentity_endpoint, netboxentity
    ):
        endpoint = netboxentity_endpoint
        response = get(api_client, endpoint, id=netboxentity.id)
        assert response.status_code == 200
        assert response.data['id'] == netboxentity.id


class TestGwPortPrefixViewSet:
    def test_when_getting_list_then_it_should_return_gwportprefixes(
        self, db, api_client, gwportprefix_endpoint, gwportprefix
    ):
        response = get(api_client, gwportprefix_endpoint)
        assert response.status_code == 200
        gw_ips = [r['gw_ip'] for r in response.data['results']]
        assert str(gwportprefix.gw_ip) in gw_ips

    def test_when_getting_specific_entry_by_gw_ip_then_it_should_return_200(
        self, db, api_client, gwportprefix_endpoint, gwportprefix
    ):
        response = api_client.get(
            f"{ENDPOINTS[gwportprefix_endpoint]}{gwportprefix.gw_ip}/"
        )
        assert response.status_code == 200
        assert response.data['gw_ip'] == str(gwportprefix.gw_ip)

    def test_when_getting_nonexistent_gw_ip_then_it_should_return_404(
        self, db, api_client, gwportprefix_endpoint
    ):
        response = api_client.get(f"{ENDPOINTS[gwportprefix_endpoint]}10.255.255.255/")
        assert response.status_code == 404

    def test_when_filtering_by_interface_then_it_should_return_matching_results(
        self, db, api_client, gwportprefix_endpoint, gwportprefix
    ):
        response = api_client.get(
            f"{ENDPOINTS[gwportprefix_endpoint]}?interface={gwportprefix.interface_id}"
        )
        assert response.status_code == 200
        gw_ips = [r['gw_ip'] for r in response.data['results']]
        assert str(gwportprefix.gw_ip) in gw_ips

    def test_when_filtering_by_interface_netbox_then_it_should_return_matching_results(
        self, db, api_client, gwportprefix_endpoint, gwportprefix
    ):
        response = api_client.get(
            f"{ENDPOINTS[gwportprefix_endpoint]}?interface__netbox={gwportprefix.interface.netbox_id}"
        )
        assert response.status_code == 200
        gw_ips = [r['gw_ip'] for r in response.data['results']]
        assert str(gwportprefix.gw_ip) in gw_ips

    def test_when_filtering_by_virtual_then_it_should_return_matching_results(
        self, db, api_client, gwportprefix_endpoint, gwportprefix
    ):
        response = api_client.get(f"{ENDPOINTS[gwportprefix_endpoint]}?virtual=False")
        assert response.status_code == 200
        gw_ips = [r['gw_ip'] for r in response.data['results']]
        assert str(gwportprefix.gw_ip) in gw_ips

    def test_it_should_be_readonly(self, db, api_client, gwportprefix_endpoint):
        response = api_client.post(ENDPOINTS[gwportprefix_endpoint], {}, format='json')
        assert response.status_code == 405


class TestMaintenanceTaskViewSetList:
    def test_when_getting_list_of_tasks_then_return_tasks(
        self, db, api_client, maintenance_endpoint, current_maintenance_task
    ):
        response = get(api_client, maintenance_endpoint)
        assert response.status_code == 200
        result_ids = [result["id"] for result in response.data["results"]]
        assert current_maintenance_task.id in result_ids

    def test_when_searching_by_description_then_return_matching_results(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        future_maintenance_task,
    ):
        response = api_client.get(
            f"{ENDPOINTS[maintenance_endpoint]}?search={current_maintenance_task.description}"
        )

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert current_maintenance_task.id in ids
        assert future_maintenance_task.id not in ids

    def test_when_filtering_by_id_then_return_matching_results(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        future_maintenance_task,
    ):
        response = api_client.get(
            f"{ENDPOINTS[maintenance_endpoint]}?id={current_maintenance_task.id}"
        )

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert current_maintenance_task.id in ids
        assert future_maintenance_task.id not in ids

    def test_when_filtering_by_description_then_return_matching_results(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        future_maintenance_task,
    ):
        response = api_client.get(
            f"{ENDPOINTS[maintenance_endpoint]}?description={current_maintenance_task.description}"
        )

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert current_maintenance_task.id in ids
        assert future_maintenance_task.id not in ids

    def test_when_filtering_by_author_then_return_matching_results(
        self, db, api_client, maintenance_endpoint, current_maintenance_task
    ):
        other_task = MaintenanceTask.objects.create(
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(hours=1),
            description="Other description",
            author="otheruser",
            state=MaintenanceTask.STATE_SCHEDULED,
        )

        response = api_client.get(
            f"{ENDPOINTS[maintenance_endpoint]}?author={current_maintenance_task.author}"
        )

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert current_maintenance_task.id in ids
        assert other_task.id not in ids

    def test_when_filtering_by_state_then_return_matching_results(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        passed_maintenance_task,
    ):
        response = api_client.get(
            f"{ENDPOINTS[maintenance_endpoint]}?state={current_maintenance_task.state}"
        )

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert current_maintenance_task.id in ids
        assert passed_maintenance_task.id not in ids

    def test_when_filtering_by_current_true_then_return_ongoing_tasks(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        passed_maintenance_task,
    ):
        response = api_client.get(f"{ENDPOINTS[maintenance_endpoint]}?current=true")

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert current_maintenance_task.id in ids
        assert passed_maintenance_task.id not in ids

    def test_when_filtering_by_current_false_then_return_not_ongoing_tasks(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        passed_maintenance_task,
        future_maintenance_task,
        canceled_maintenance_task,
    ):
        response = api_client.get(f"{ENDPOINTS[maintenance_endpoint]}?current=false")

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert passed_maintenance_task.id in ids
        assert future_maintenance_task.id in ids
        assert canceled_maintenance_task.id in ids
        assert current_maintenance_task.id not in ids

    def test_when_filtering_by_past_true_then_return_passed_tasks(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        passed_maintenance_task,
    ):
        response = api_client.get(f"{ENDPOINTS[maintenance_endpoint]}?past=true")

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert passed_maintenance_task.id in ids
        assert current_maintenance_task.id not in ids

    def test_when_filtering_by_past_false_then_return_current_or_future_tasks(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        passed_maintenance_task,
        future_maintenance_task,
    ):
        response = api_client.get(f"{ENDPOINTS[maintenance_endpoint]}?past=false")

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert future_maintenance_task.id in ids
        assert current_maintenance_task.id in ids
        assert passed_maintenance_task.id not in ids

    def test_when_filtering_by_future_true_then_return_future_tasks(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        future_maintenance_task,
    ):
        response = api_client.get(f"{ENDPOINTS[maintenance_endpoint]}?future=true")

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert future_maintenance_task.id in ids
        assert current_maintenance_task.id not in ids

    def test_when_filtering_by_endless_true_then_return_tasks_with_end_time_infinite(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        endless_maintenance_task,
    ):
        response = api_client.get(f"{ENDPOINTS[maintenance_endpoint]}?endless=true")

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert endless_maintenance_task.id in ids
        assert current_maintenance_task.id not in ids

    def test_when_filtering_by_endless_false_then_return_finite_tasks(
        self,
        db,
        api_client,
        maintenance_endpoint,
        current_maintenance_task,
        passed_maintenance_task,
        future_maintenance_task,
        endless_maintenance_task,
    ):
        response = api_client.get(f"{ENDPOINTS[maintenance_endpoint]}?endless=false")

        assert response.status_code == 200

        ids = [result['id'] for result in response.data['results']]
        assert current_maintenance_task.id in ids
        assert passed_maintenance_task.id in ids
        assert future_maintenance_task.id in ids
        assert endless_maintenance_task.id not in ids


class TestMaintenanceTaskViewSetRetrieve:
    def test_when_getting_specific_task_then_return_task(
        self, db, api_client, maintenance_endpoint, current_maintenance_task
    ):
        response = get(api_client, maintenance_endpoint, id=current_maintenance_task.id)
        assert response.status_code == 200
        assert response.data["id"] == current_maintenance_task.id

    def test_when_getting_specific_task_with_components_then_list_components(
        self, db, api_client, maintenance_endpoint, current_maintenance_task, localhost
    ):
        response = get(api_client, maintenance_endpoint, id=current_maintenance_task.id)
        assert response.status_code == 200
        assert localhost.pk in response.data["components"]["netbox"]


class TestMaintenanceTaskViewSetCreate:
    def test_given_task_without_end_time_then_create_infinite_task(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        start_time = datetime.now()
        data = {
            "start_time": start_time.isoformat(),
            "description": "Test",
            "author": admin_username,
            "components": {"room": ["myroom"]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        assert task.start_time == start_time
        assert task.end_time == INFINITY

    def test_given_task_end_time_none_then_create_infinite_task(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        start_time = datetime.now()
        data = {
            "start_time": start_time.isoformat(),
            "end_time": None,
            "description": "Test",
            "author": admin_username,
            "components": {"room": ["myroom"]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        assert task.start_time == start_time
        assert task.end_time == INFINITY

    def test_given_task_with_end_time_then_create_finite_task(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        start_time = datetime.now()
        end_time = datetime.now() + timedelta(days=1)
        data = {
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "description": "Test",
            "author": admin_username,
            "components": {"room": ["myroom"]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        assert task.start_time == start_time
        assert task.end_time == end_time

    def test_given_task_with_end_time_in_past_then_create_passed_task(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        start_time = datetime.now() - timedelta(days=2)
        end_time = datetime.now() - timedelta(days=1)
        data = {
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "description": "Test",
            "author": admin_username,
            "components": {"room": ["myroom"]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        assert task.state == MaintenanceTask.STATE_PASSED

    def test_given_invalid_start_time_then_return_400(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        response = create(
            api_client,
            maintenance_endpoint,
            {
                "start_time": "invalid",
                "description": "Test",
                "author": admin_username,
                "components": {"room": ["myroom"]},
            },
        )
        assert response.status_code == 400
        assert "Datetime has wrong format" in str(response.data["start_time"])

    def test_given_invalid_end_time_then_return_400(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        response = create(
            api_client,
            maintenance_endpoint,
            {
                "start_time": datetime.now().isoformat(),
                "end_time": "invalid",
                "description": "Test",
                "author": admin_username,
                "components": {"room": ["myroom"]},
            },
        )
        assert response.status_code == 400
        assert "Datetime has wrong format" in str(response.data["end_time"])

    def test_given_end_time_before_start_time_then_return_400(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        response = create(
            api_client,
            maintenance_endpoint,
            {
                "start_time": (datetime.now() + timedelta(days=1)).isoformat(),
                "end_time": datetime.now().isoformat(),
                "description": "Test",
                "author": admin_username,
                "components": {"room": ["myroom"]},
            },
        )
        assert response.status_code == 400
        assert "End_time must be later than start_time" in str(response.data)

    def test_given_non_existent_author_then_return_400(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        response = create(
            api_client,
            maintenance_endpoint,
            {
                "start_time": datetime.now().isoformat(),
                "description": "Test",
                "author": "doesnotexist",
                "components": {"room": ["myroom"]},
            },
        )
        assert response.status_code == 400
        assert "No account with this login exists" in str(response.data["author"])

    def test_given_task_with_rooms_then_create_task(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        second_room = Room(id="secondroom", location_id="mylocation")
        second_room.save()
        data = {
            "start_time": datetime.now().isoformat(),
            "description": "Test",
            "author": admin_username,
            "components": {"room": ["myroom", second_room.pk]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        component_pks = [component.id for component in task.get_components()]
        assert "myroom" in component_pks
        assert second_room.pk in component_pks

    def test_given_task_with_netbox_then_create_task(
        self,
        db,
        api_client,
        maintenance_endpoint,
        admin_username,
        localhost,
    ):
        data = {
            "start_time": datetime.now().isoformat(),
            "description": "Test",
            "author": admin_username,
            "components": {"netbox": [localhost.id]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        component_pks = [component.id for component in task.get_components()]
        assert localhost.id in component_pks

    def test_given_task_with_location_then_create_task(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        data = {
            "start_time": datetime.now().isoformat(),
            "description": "Test",
            "author": admin_username,
            "components": {"location": ["mylocation"]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        component_pks = [component.id for component in task.get_components()]
        assert "mylocation" in component_pks

    def test_given_task_with_netboxgroup_then_create_task(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        netboxgroup = NetboxGroup.objects.first()
        data = {
            "start_time": datetime.now().isoformat(),
            "description": "Test",
            "author": admin_username,
            "components": {"netboxgroup": [netboxgroup.id]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        component_pks = [component.id for component in task.get_components()]
        assert netboxgroup.id in component_pks

    def test_given_task_with_service_then_create_task(
        self, db, api_client, maintenance_endpoint, localhost, admin_username
    ):
        service = Service(netbox=localhost)
        service.save()
        data = {
            "start_time": datetime.now().isoformat(),
            "description": "Test",
            "author": admin_username,
            "components": {"service": [service.id]},
        }
        response = create(api_client, maintenance_endpoint, data)
        assert response.status_code == 201
        task = MaintenanceTask.objects.filter(description=data['description']).first()
        assert task
        component_pks = [component.id for component in task.get_components()]
        assert service.id in component_pks

    def test_given_no_components_then_return_400(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        response = create(
            api_client,
            maintenance_endpoint,
            {
                "start_time": datetime.now().isoformat(),
                "description": "Test",
                "author": admin_username,
                "components": {},
            },
        )
        assert response.status_code == 400
        assert "No components selected" in str(response.data["components"])

    def test_given_non_existing_netbox_id_then_return_400(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        response = create(
            api_client,
            maintenance_endpoint,
            {
                "start_time": datetime.now().isoformat(),
                "description": "Test",
                "author": admin_username,
                "components": {"netbox": [99999]},
            },
        )
        assert response.status_code == 400
        assert "netbox: no elements with the given identifiers found" in str(
            response.data["components"]
        )

    def test_given_non_number_netbox_id_then_return_400(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        response = create(
            api_client,
            maintenance_endpoint,
            {
                "start_time": datetime.now().isoformat(),
                "description": "Test",
                "author": admin_username,
                "components": {"netbox": ["notanumber"]},
            },
        )
        assert response.status_code == 400
        assert "A valid integer is required" in str(response.data["components"])

    def test_given_non_string_room_id_then_return_400(
        self, db, api_client, maintenance_endpoint, admin_username
    ):
        response = create(
            api_client,
            maintenance_endpoint,
            {
                "start_time": datetime.now().isoformat(),
                "description": "Test",
                "author": admin_username,
                "components": {"room": [{"wrong": "type"}]},
            },
        )
        assert response.status_code == 400
        assert "Not a valid string" in str(response.data["components"])


class TestMaintenanceTaskViewSetDestroy:
    def test_when_deleting_task_then_delete_task_and_components(
        self, db, api_client, maintenance_endpoint, current_maintenance_task
    ):
        response = delete(
            api_client, maintenance_endpoint, id=current_maintenance_task.id
        )
        assert response.status_code == 204
        assert not MaintenanceTask.objects.filter(
            id=current_maintenance_task.id
        ).exists()
        assert not MaintenanceComponent.objects.filter(
            maintenance_task_id=current_maintenance_task.id
        ).exists()


# Helpers


def create_token_endpoint(token, name):
    token.endpoints = {name: ENDPOINTS.get(name)}
    token.save()


def get(api_client, endpoint, id=None):
    endpoint = ENDPOINTS[endpoint]
    if id:
        endpoint = endpoint + force_str(id) + '/'
    return api_client.get(endpoint)


def create(api_client, endpoint, data):
    """Sends a post request to endpoint with data"""
    return api_client.post(ENDPOINTS[endpoint], data, format='json')


def update(api_client, endpoint, id, data):
    """Sends a patch request to endpoint with data"""
    return api_client.patch(
        ENDPOINTS[endpoint] + force_str(id) + '/', data, format='json'
    )


def delete(api_client, endpoint, id):
    """Sends a delete request to endpoint"""
    return api_client.delete(ENDPOINTS[endpoint] + force_str(id) + '/')


@pytest.mark.parametrize(
    "urlname, arg",
    [
        ("api:1:alert-detail", 1),
        ("api:1:alert-list", None),
        ("api:1:interface-detail", 1),
        ("api:1:interface-list", None),
        ("api:1:netbox-list", None),
        ("api:1:prefix-usage-list", None),
        ("api:1:rack-detail", 1),
        ("api:1:room-list", None),
    ],
)
def test_api_urls_should_resolve(urlname, arg):
    """Regression test to verify that the view names generated by Django REST framework
    are still valid.
    """
    if arg is None:
        assert reverse(urlname)
    else:
        assert reverse(urlname, args=(arg,))


def patch_object_with_aliases(api_client, token, endpoint, object_id):
    create_token_endpoint(token, endpoint)
    aliases = [f"test{object_id}alias1", f"test{object_id}alias2"]
    api_client.patch(
        f"/api/1/{endpoint}/{object_id}/",
        {'aliases': aliases},
        format='json',
    )

    return aliases


# Fixtures


@pytest.fixture()
def serializer_models(db, localhost, admin_account):
    """Fixture for testing API serializers

    - unrecognized_neighbor
    - auditlog
    """
    from nav.models import cabling, event, manage, rack
    from nav.auditlog import models as auditlog

    netbox = localhost

    group = manage.NetboxGroup.objects.all()[0]
    manage.NetboxCategory(netbox=netbox, category=group).save()

    interface = manage.Interface(
        netbox=netbox, ifindex=1, ifname='if1', ifdescr='ifdescr', iftype=1, speed=10
    )
    interface.save()
    manage.Cam(
        sysname='asd', mac='aa:aa:aa:aa:aa:aa', ifindex=1, end_time=datetime.now()
    ).save()
    manage.Arp(
        sysname='asd',
        mac='aa:bb:cc:dd:ee:ff',
        ip='123.123.123.123',
        end_time=datetime.now(),
    ).save()
    manage.Prefix(net_address='123.123.123.123').save()
    manage.Vlan(vlan=10, net_type_id='lan').save()
    rack.Rack(room_id='myroom').save()
    cabel = cabling.Cabling(room_id='myroom', jack='1')
    cabel.save()
    cabling.Patch(interface=interface, cabling=cabel).save()

    source = event.Subsystem.objects.get(pk='pping')
    target = event.Subsystem.objects.get(pk='eventEngine')
    event_type = event.EventType.objects.get(pk='boxState')

    boxdown_id = 3

    event.EventQueue(
        source=source, target=target, event_type=event_type, netbox=netbox
    ).save()
    event.AlertHistory(
        source=source,
        event_type=event_type,
        netbox=netbox,
        start_time=datetime.now() - timedelta(days=1),
        value=1,
        severity=3,
        alert_type_id=boxdown_id,
        end_time=INFINITY,
    ).save()
    auditlog.LogEntry.add_log_entry(admin_account, verb='verb', template='asd')
    manage.Usage(id='ans', description='Ansatte').save()
    manage.Usage(id='student', description='Studenter').save()


@pytest.fixture()
def alias_filter_models(localhost):
    """Fixture for testing alias based filtering"""
    from nav.models import cabling, manage, rack

    location = manage.Location(
        id='anotherlocation',
        description='Random location',
    )
    location.save()

    room = manage.Room(
        id='anotherroom',
        location_id='anotherlocation',
        description='Random room',
    )
    room.save()
    netbox = manage.Netbox(
        ip='127.0.0.2',
        sysname='test-gsw-2.example.org',
        organization_id='myorg',
        room_id='anotherroom',
        category_id='SW',
    )
    netbox.save()
    interface = manage.Interface(
        netbox=netbox, ifindex=1, ifname='if1', ifdescr='ifdescr', iftype=1, speed=10
    )
    interface.save()

    # Objects in relevant room / location
    rack.Rack(room_id='myroom').save()
    cabling1 = cabling.Cabling(room_id='myroom', target_room='myroom', jack='1')
    cabling1.save()
    cabling.Patch(interface=interface, cabling=cabling1).save()

    # Objects that should not be found
    rack2 = rack.Rack(room_id='anotherroom')
    rack2.save()
    cabling2 = cabling.Cabling(
        room_id='anotherroom', target_room='anotherroom', jack='1'
    )
    cabling2.save()
    cabling.Patch(interface=interface, cabling=cabling2).save()


@pytest.fixture()
def oui(db):
    oui = OUI(oui='aa:bb:cc:00:00:00', vendor='myvendor')
    oui.save()
    yield oui
    oui.delete()


@pytest.fixture()
def vendor_endpoint(db, token):
    endpoint = 'vendor'
    create_token_endpoint(token, endpoint)
    return endpoint


@pytest.fixture()
def netboxentity_endpoint(db, token):
    endpoint = 'netboxentity'
    create_token_endpoint(token, endpoint)
    return endpoint


@pytest.fixture()
def netboxentity(db, localhost):
    netbox_entity = NetboxEntity(netbox=localhost, index=0)
    netbox_entity.save()
    yield netbox_entity
    netbox_entity.delete()


@pytest.fixture()
def gwportprefix_endpoint(db, token):
    endpoint = 'gwportprefix'
    create_token_endpoint(token, endpoint)
    return endpoint


@pytest.fixture()
def gwportprefix(db, localhost):
    vlan = Vlan(net_type_id='lan')
    vlan.save()
    prefix = Prefix(net_address='10.0.0.0/24', vlan=vlan)
    prefix.save()
    interface = Interface(
        netbox=localhost,
        ifindex=10,
        ifname='Vlan10',
        ifdescr='Vlan10',
        iftype=1,
        speed=1000,
    )
    interface.save()
    gwpp = GwPortPrefix(
        interface=interface,
        prefix=prefix,
        gw_ip='10.0.0.1',
        virtual=False,
    )
    gwpp.save()
    yield gwpp
    gwpp.delete()
    interface.delete()
    prefix.delete()
    vlan.delete()


@pytest.fixture()
def maintenance_endpoint(db, token):
    endpoint = 'maintenance'
    create_token_endpoint(token, endpoint)
    return endpoint


@pytest.fixture
def current_maintenance_task(db, localhost):
    task = MaintenanceTask(
        start_time=datetime.now(),
        end_time=datetime.now() + timedelta(hours=1),
        description="Test task",
        author="testuser",
        state=MaintenanceTask.STATE_SCHEDULED,
    )
    task.save()
    MaintenanceComponent.objects.create(
        maintenance_task=task,
        key=localhost._meta.db_table,
        value=localhost.pk,
        description=f"netbox {localhost.id}",
    )
    return task


@pytest.fixture
def passed_maintenance_task(db):
    task = MaintenanceTask.objects.create(
        start_time=datetime.now() - timedelta(days=2),
        end_time=datetime.now() - timedelta(days=1),
        description="Passed maintenance task",
        author="testuser",
        state=MaintenanceTask.STATE_PASSED,
    )
    yield task


@pytest.fixture
def future_maintenance_task(db):
    task = MaintenanceTask.objects.create(
        start_time=datetime.now() + timedelta(days=2),
        end_time=datetime.now() + timedelta(days=3),
        description="Future maintenance task",
        author="testuser",
        state=MaintenanceTask.STATE_SCHEDULED,
    )
    yield task


@pytest.fixture
def canceled_maintenance_task(db):
    task = MaintenanceTask.objects.create(
        start_time=datetime.now(),
        end_time=datetime.now() + timedelta(days=1),
        description="Canceled maintenance task",
        author="testuser",
        state=MaintenanceTask.STATE_CANCELED,
    )
    yield task


@pytest.fixture
def endless_maintenance_task(db):
    task = MaintenanceTask.objects.create(
        start_time=datetime.now(),
        end_time=INFINITY,
        description="Other description",
        author="testuser",
        state=MaintenanceTask.STATE_SCHEDULED,
    )
    yield task
