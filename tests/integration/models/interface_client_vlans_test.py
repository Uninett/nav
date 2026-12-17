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
"""Tests for Interface.get_client_vlans()"""

import pytest

from nav.models.manage import ClientVlan, InterfaceAccessSession


class TestInterfaceGetClientVlans:
    def test_when_there_are_no_sessions_then_it_should_return_an_empty_list(self, port):
        assert port.get_client_vlans() == []

    def test_when_sessions_share_vlans_then_it_should_count_sessions_per_vlan(
        self, port, add_session
    ):
        for tag in (3017, 3012, 3012):
            add_session(vlan_tag=tag)

        assert port.get_client_vlans() == [
            ClientVlan(tag=3012, is_voice=False, session_count=2),
            ClientVlan(tag=3017, is_voice=False, session_count=1),
        ]

    def test_when_session_has_no_vlan_then_it_should_be_ignored(
        self, port, add_session
    ):
        add_session(vlan_tag=None)

        assert port.get_client_vlans() == []

    def test_when_session_is_in_voice_domain_then_its_vlan_should_be_marked_as_voice(
        self, port, add_session
    ):
        add_session(vlan_tag=200, domain=InterfaceAccessSession.DOMAIN_VOICE)

        assert port.get_client_vlans() == [
            ClientVlan(tag=200, is_voice=True, session_count=1)
        ]

    def test_when_vlan_is_used_for_data_and_voice_then_it_should_be_listed_twice(
        self, port, add_session
    ):
        for domain in (
            InterfaceAccessSession.DOMAIN_DATA,
            InterfaceAccessSession.DOMAIN_VOICE,
        ):
            add_session(vlan_tag=200, domain=domain)

        assert port.get_client_vlans() == [
            ClientVlan(tag=200, is_voice=False, session_count=1),
            ClientVlan(tag=200, is_voice=True, session_count=1),
        ]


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
