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
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for
# more details.  You should have received a copy of the GNU General Public
# License along with NAV. If not, see <http://www.gnu.org/licenses/>.
#
"""Tests for the graph urls of prefixes and VLANs"""

from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from nav.models.manage import Prefix, Vlan


def get_query(url):
    return parse_qs(urlsplit(url).query)


class TestPrefixGetGraphUrl:
    def get_query(self):
        prefix = Prefix(net_address='192.0.2.0/24', vlan=Vlan(vlan=10, net_ident='lab'))
        return get_query(prefix.get_graph_url())

    def test_it_should_have_the_address_as_title_and_the_vlan_as_subtitle(self):
        query = self.get_query()
        assert query['title'] == ['192.0.2.0/24']
        assert query['subtitle'] == ['VLAN 10 (lab)']

    def test_it_should_ask_for_whole_numbers(self):
        query = self.get_query()
        assert query['valueformat'] == ['integer']


class TestVlanGetGraphUrl:
    def get_query(self, family, net_address):
        vlan = Vlan(vlan=10, net_ident='lab')
        with patch.object(Vlan, 'prefixes') as prefixes:
            prefixes.extra.return_value = [Prefix(net_address=net_address)]
            return get_query(vlan.get_graph_url(family))

    def test_when_family_is_ipv4_then_it_should_have_vlan_title_and_ipv4_subtitle(
        self,
    ):
        query = self.get_query(4, '192.0.2.0/24')
        assert query['title'] == ['VLAN 10 (lab)']
        assert query['subtitle'] == ['Total IPv4 addresses - stacked']

    def test_when_family_is_ipv6_then_it_should_have_ipv6_subtitle(self):
        query = self.get_query(6, '2001:db8::/64')
        assert query['subtitle'] == ['Total IPv6 addresses - stacked']

    def test_it_should_ask_for_whole_numbers(self):
        query = self.get_query(4, '192.0.2.0/24')
        assert query['valueformat'] == ['integer']
