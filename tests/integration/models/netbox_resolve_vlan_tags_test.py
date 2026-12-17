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
"""Tests for Netbox.resolve_vlan_tags()"""

import pytest

from nav.models.manage import GwPortPrefix, Prefix, Vlan


class TestNetboxResolveVlanTags:
    def test_when_tag_is_not_known_on_device_then_it_should_map_to_none(
        self, box, make_vlan
    ):
        make_vlan(100)

        assert box.resolve_vlan_tags([100]) == {100: None}

    def test_when_tag_is_only_known_on_another_device_then_it_should_map_to_none(
        self, box, netbox_factory, interface_factory, make_vlan, add_router_port
    ):
        other_box = netbox_factory("other-sw.example.org", "10.6.0.2")
        other_port = interface_factory(other_box, "1", 1)
        other_port.swport_vlans.create(vlan=make_vlan(100))
        add_router_port(other_port, make_vlan(200))

        assert box.resolve_vlan_tags([100, 200]) == {100: None, 200: None}

    def test_when_vlan_is_detected_on_switch_port_then_it_should_map_to_that_vlan(
        self, box, port, make_vlan
    ):
        make_vlan(100, "elsewhere")
        detected = make_vlan(100, "here")
        port.swport_vlans.create(vlan=detected)

        assert box.resolve_vlan_tags([100]) == {100: detected}

    def test_when_vlan_is_detected_on_several_ports_then_it_should_not_be_ambiguous(
        self, box, port, interface_factory, make_vlan
    ):
        vlan = make_vlan(100)
        for interface in (port, interface_factory(box, "2", 2)):
            interface.swport_vlans.create(vlan=vlan)

        assert box.resolve_vlan_tags([100]) == {100: vlan}

    def test_when_several_vlans_have_the_tag_then_it_should_map_to_none(
        self, box, port, make_vlan
    ):
        for ident in ("one", "two"):
            port.swport_vlans.create(vlan=make_vlan(100, ident))

        assert box.resolve_vlan_tags([100]) == {100: None}

    def test_when_detected_vlans_are_ambiguous_then_it_should_ignore_router_ports(
        self, box, port, make_vlan, add_router_port
    ):
        vlans = [make_vlan(100, ident) for ident in ("one", "two")]
        for vlan in vlans:
            port.swport_vlans.create(vlan=vlan)
        add_router_port(port, vlans[0])

        assert box.resolve_vlan_tags([100]) == {100: None}

    def test_when_device_has_router_port_in_vlan_then_it_should_map_to_that_vlan(
        self, box, port, make_vlan, add_router_port
    ):
        vlan = make_vlan(100)
        add_router_port(port, vlan)

        assert box.resolve_vlan_tags([100]) == {100: vlan}

    def test_when_sources_disagree_then_it_should_prefer_the_detected_vlan(
        self, box, port, make_vlan, add_router_port
    ):
        detected = make_vlan(100, "detected")
        port.swport_vlans.create(vlan=detected)
        add_router_port(port, make_vlan(100, "routed"))

        assert box.resolve_vlan_tags([100]) == {100: detected}

    def test_when_tags_are_resolved_by_different_sources_then_it_should_map_them_all(
        self, box, port, make_vlan, add_router_port
    ):
        detected, routed = make_vlan(100), make_vlan(200)
        port.swport_vlans.create(vlan=detected)
        add_router_port(port, routed)

        assert box.resolve_vlan_tags([100, 200, 300]) == {
            100: detected,
            200: routed,
            300: None,
        }


@pytest.fixture()
def box(netbox_factory):
    return netbox_factory("access-sw.example.org", "10.6.0.1")


@pytest.fixture()
def port(box, interface_factory):
    return interface_factory(box, "1", 1)


@pytest.fixture()
def make_vlan(db):
    def _make(tag, ident=None):
        return Vlan.objects.create(vlan=tag, net_ident=ident, net_type_id="lan")

    return _make


@pytest.fixture()
def add_router_port(db):
    def _add(interface, vlan):
        prefix = Prefix.objects.create(net_address="10.100.0.0/24", vlan=vlan)
        GwPortPrefix.objects.create(
            interface=interface, prefix=prefix, gw_ip="10.100.0.1"
        )

    return _add
