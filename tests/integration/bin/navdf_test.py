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
"""Integration tests for the navdf CLI tool"""

import pytest

from nav.bin.navdf import main
from .utils import run_cli

ONLY_LOCALHOST = "filter(sysname='localhost.example.org')"
ONLY_TEST_BOXES = "filter(sysname__in=('localhost.example.org', 'zzz.example.org'))"


class TestNavdfOutput:
    def test_when_no_output_is_given_then_it_should_list_sysnames(
        self, localhost, capsys
    ):
        assert run_cli(main, ONLY_LOCALHOST) == 0
        assert capsys.readouterr().out == "localhost.example.org\n"

    def test_when_output_is_ip_then_it_should_list_ip_addresses(
        self, localhost, capsys
    ):
        assert run_cli(main, "--output", "ip", ONLY_LOCALHOST) == 0
        assert capsys.readouterr().out == "127.0.0.1\n"

    def test_when_output_is_a_field_list_then_it_should_list_fields_in_given_order(
        self, localhost, capsys
    ):
        assert run_cli(main, "--output", "ip,sysname", ONLY_LOCALHOST) == 0
        assert capsys.readouterr().out == "127.0.0.1,localhost.example.org\n"

    def test_when_field_list_has_spaces_then_it_should_ignore_them(
        self, localhost, capsys
    ):
        assert run_cli(main, "--output", "ip, sysname", ONLY_LOCALHOST) == 0
        assert capsys.readouterr().out == "127.0.0.1,localhost.example.org\n"

    def test_when_output_has_unsupported_field_then_it_should_exit_with_usage_error(
        self, capsys
    ):
        assert run_cli(main, "--output", "sysname,mac") == 2
        assert "unsupported field 'mac'" in capsys.readouterr().err


class TestNavdfSorting:
    def test_when_no_output_is_given_then_it_should_sort_by_sysname(
        self, localhost, zzz_netbox, capsys
    ):
        assert run_cli(main, ONLY_TEST_BOXES) == 0
        assert capsys.readouterr().out == "localhost.example.org\nzzz.example.org\n"

    def test_when_sysname_is_listed_first_then_it_should_sort_by_sysname(
        self, localhost, zzz_netbox, capsys
    ):
        assert run_cli(main, "--output", "sysname,ip", ONLY_TEST_BOXES) == 0
        assert capsys.readouterr().out == (
            "localhost.example.org,127.0.0.1\nzzz.example.org,9.0.0.1\n"
        )

    def test_when_ip_is_listed_first_then_it_should_sort_numerically_by_ip(
        self, localhost, zzz_netbox, capsys
    ):
        assert run_cli(main, "--output", "ip,sysname", ONLY_TEST_BOXES) == 0
        assert capsys.readouterr().out == (
            "9.0.0.1,zzz.example.org\n127.0.0.1,localhost.example.org\n"
        )


@pytest.fixture
def zzz_netbox(netbox_factory):
    """A device that sorts after localhost by sysname, but before it by IP"""
    return netbox_factory("zzz.example.org", "9.0.0.1")
