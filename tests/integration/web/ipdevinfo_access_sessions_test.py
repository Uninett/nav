#
# Copyright (C) 2026 Sikt
#
# This file is part of Network Administration Visualized (NAV).
#
# NAV is free software: you can redistribute it and/or modify it under the
# terms of the GNU General Public License version 3 as published by the Free
# Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License along with
# NAV. If not, see <http://www.gnu.org/licenses/>.
#
"""Tests for access sessions on the port details page"""

from datetime import datetime, timedelta

import pytest
from django.test import Client
from django.utils.encoding import smart_str

from nav.django.utils import reverse_with_query
from nav.models.manage import InterfaceAccessSession as Session
from nav.models.manage import IpdevpollJobLog, Vlan
from nav.models.profiles import AccountGroup
from nav.web.ipdevinfo.access_sessions import (
    MAX_SESSIONS_WITHOUT_SCROLLING,
    get_access_session_info,
)

CLIENT_MAC = "00:00:5e:00:53:01"
USERNAME = "someone@example.org"


class TestPortDetailsAccessSessions:
    def test_when_port_has_sessions_then_page_should_list_them(
        self, client, port, add_session, log_job
    ):
        log_job()
        add_session(vlan_tag=3012)

        content = get_page(client, port)

        assert 'id="access-sessions"' in content
        assert "3012</a>" in content

    def test_when_vlan_is_known_on_device_then_page_should_link_to_its_details(
        self, client, port, add_session
    ):
        vlan = Vlan.objects.create(vlan=3012, net_ident="students", net_type_id="lan")
        port.swport_vlans.create(vlan=vlan)
        add_session(vlan_tag=3012)

        content = get_page(client, port)

        link = (
            f'<a href="{vlan.get_absolute_url()}" '
            'title="Details of VLAN 3012 (students)">'
        )
        assert f"{link}3012 (students)</a>" in content  # in the list of client VLANs
        assert f"{link}3012</a>" in content  # in the table of sessions

    def test_when_vlan_is_not_known_on_device_then_page_should_link_to_vlan_search(
        self, client, port, add_session
    ):
        add_session(vlan_tag=3012)

        url = reverse_with_query("vlan-index", query=3012)
        link = f'<a href="{url}" title="Search for VLAN 3012">3012</a>'
        assert get_page(client, port).count(link) == 2

    def test_when_device_has_no_sessions_then_page_should_not_mention_client_vlans(
        self, client, port, log_job
    ):
        log_job()

        content = get_page(client, port)

        assert "Client VLANs" not in content
        assert 'id="access-sessions"' not in content

    def test_when_only_other_ports_have_sessions_then_page_should_show_client_vlans(
        self, client, port, interface_factory
    ):
        other_port = interface_factory(port.netbox, "GigabitEthernet1/0/2", 2)
        other_port.access_sessions.create(session_key="0", vlan_tag=3012)

        content = get_page(client, port)

        assert "Client VLANs" in content
        assert "3012" not in content
        assert 'id="access-sessions"' not in content

    def test_when_no_session_has_a_vlan_then_page_should_say_none_assigned(
        self, client, port, add_session
    ):
        add_session(vlan_tag=None)

        # Both in the list of client VLANs and in the table of sessions
        assert get_page(client, port).count("None assigned") == 2

    def test_when_collection_time_is_unknown_then_page_should_warn_about_it(
        self, client, port, add_session
    ):
        add_session()

        assert "Collection time unknown" in get_page(client, port)

    @pytest.mark.parametrize(
        "age,expected", [(timedelta(), False), (timedelta(hours=1), True)]
    )
    def test_when_collection_has_age_then_page_should_only_mark_old_ones_as_overdue(
        self, client, port, add_session, log_job, age, expected
    ):
        log_job(age)
        add_session()

        content = get_page(client, port)

        assert "Collection time unknown" not in content
        assert (">Overdue<" in content) is expected

    def test_when_method_is_unknown_then_page_should_still_show_method_column(
        self, client, port, add_session
    ):
        add_session(method=Session.METHOD_UNKNOWN)

        assert "<th>Method</th>" in get_page(client, port)

    def test_when_vlan_is_used_for_voice_then_page_should_mark_it_as_voice(
        self, client, port, add_session
    ):
        add_session(vlan_tag=200, domain=Session.DOMAIN_VOICE)

        assert "(voice)" in get_page(client, port)

    def test_when_there_are_many_sessions_then_page_should_make_them_scrollable(
        self, client, port, add_session
    ):
        for _ in range(MAX_SESSIONS_WITHOUT_SCROLLING + 1):
            add_session()

        assert 'class="scrollable-table"' in get_page(client, port)

    def test_when_user_is_admin_then_page_should_show_client_identity(
        self, client, port, add_session
    ):
        add_session(client_mac=CLIENT_MAC, username=USERNAME)

        content = get_page(client, port)

        assert CLIENT_MAC in content
        assert USERNAME in content

    def test_when_user_is_not_admin_then_page_should_not_show_client_identity(
        self, non_admin_client, port, add_session
    ):
        add_session(vlan_tag=3012, client_mac=CLIENT_MAC, username=USERNAME)

        content = get_page(non_admin_client, port)

        assert 'id="access-sessions"' in content
        assert CLIENT_MAC not in content
        assert USERNAME not in content


class TestGetAccessSessionInfo:
    def test_when_no_identity_was_collected_then_it_should_hide_identity_from_admins(
        self, port, add_session
    ):
        add_session()

        assert not get_access_session_info(port, may_see_identity=True).show_identity

    def test_when_session_has_failed_then_it_should_be_listed_first(
        self, port, add_session
    ):
        add_session(vlan_tag=1, status=Session.STATUS_AUTHORIZED)
        failed = add_session(vlan_tag=2, status=Session.STATUS_AUTHORIZATION_FAILED)

        info = get_access_session_info(port, may_see_identity=False)

        assert info.sessions[0] == failed

    @pytest.mark.parametrize("extra_sessions,expected", [(0, False), (1, True)])
    def test_when_session_count_varies_then_it_should_only_need_scrolling_above_limit(
        self, port, add_session, extra_sessions, expected
    ):
        for _ in range(MAX_SESSIONS_WITHOUT_SCROLLING + extra_sessions):
            add_session()

        info = get_access_session_info(port, may_see_identity=False)

        assert info.needs_scrolling is expected


@pytest.fixture()
def port(netbox_factory, interface_factory):
    box = netbox_factory("access-sw.example.org", "10.6.0.1")
    return interface_factory(box, "GigabitEthernet1/0/1", 1)


@pytest.fixture()
def add_session(port):
    def _add(**kwargs):
        key = str(port.access_sessions.count())
        return port.access_sessions.create(session_key=key, **kwargs)

    return _add


@pytest.fixture()
def log_job(port):
    def _log(age=timedelta()):
        run = IpdevpollJobLog.objects.create(
            netbox=port.netbox,
            job_name="access_sessions",
            duration=1.0,
            success=True,
            interval=900,
        )
        # end_time is set automatically on creation, so it must be changed later
        run.end_time = datetime.now() - age
        run.save()

    return _log


@pytest.fixture()
def non_admin_client(non_admin_account, log_in):
    non_admin_account.groups.add(
        AccountGroup.objects.get(pk=AccountGroup.AUTHENTICATED_GROUP)
    )
    client = Client()
    log_in(client, non_admin_account.login, "password")
    return client


def get_page(client, port) -> str:
    response = client.get(port.get_absolute_url())
    assert response.status_code == 200
    return smart_str(response.content)
