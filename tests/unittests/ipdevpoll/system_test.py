# ruff: noqa E501

from unittest import TestCase

import pytest

from nav.ipdevpoll.plugins.system import parse_version

# Real sysDescr values from Junos devices, mapped to their full release names
JUNOS_SYSDESCRS = [
    pytest.param(
        "Juniper Networks, Inc. srx380-poe-ac internet router, kernel JUNOS 23.4R2-S8.13, Build date: 2026-09-11 03:36:45 UTC Copyright (c) 1996-2026 Juniper Networks, Inc.",
        "23.4R2-S8.13",
        id="srx380",
    ),
    pytest.param(
        "Juniper Networks, Inc. ex2200-48t-4g Ethernet Switch, kernel JUNOS 12.3R12-S21, Build date: 2022-03-02 16:26:30 UTC Copyright (c) 1996-2022 Juniper Networks, Inc.",
        "12.3R12-S21",
        id="ex2200",
    ),
    pytest.param(
        "Juniper Networks, Inc. ex4300-48t Ethernet Switch, kernel JUNOS 18.4R2-S3, Build date: 2019-12-26 21:46:32 UTC Copyright (c) 1996-2019 Juniper Networks, Inc.",
        "18.4R2-S3",
        id="ex4300",
    ),
    pytest.param(
        "Juniper Networks, Inc. qfx5120-48y-8c Ethernet Switch, kernel JUNOS 25.2R2-S2.2, Build date: 2026-09-18 07:03:26 UTC Copyright (c) 1996-2026 Juniper Networks, Inc.",
        "25.2R2-S2.2",
        id="qfx5120",
    ),
    pytest.param(
        "Juniper Networks, Inc. JNP204 [MX204] internet router, kernel JUNOS 23.4R2-S8.13, Build date: 2026-09-11 03:26:13 UTC Copyright (c) 1996-2026 Juniper Networks, Inc.",
        "23.4R2-S8.13",
        id="mx204",
    ),
    pytest.param(
        "Juniper Networks, Inc. ptx10001-36mr , kernel JUNOS 24.4R2-S3.7-EVO, Copyright (c) 1996-2026 Juniper Networks, Inc.",
        "24.4R2-S3.7-EVO",
        id="ptx10001-evo",
    ),
    pytest.param(
        "Juniper Networks, Inc. ex4550-32f internet router, kernel JUNOS 12.2R5.3, Build date: 2013-06-28 06:55:45 UTC Copyright (c) 1996-2013 Juniper Networks, Inc.",
        "12.2R5.3",
        id="ex4550-no-suffix",
    ),
]


class TestParseVersionOnJunos:
    @pytest.mark.parametrize("sysdescr, expected", JUNOS_SYSDESCRS)
    def test_when_sysdescr_is_from_junos_then_it_should_return_the_full_release(
        self, sysdescr, expected
    ):
        assert parse_version(sysdescr) == expected

    def test_when_junos_is_not_uppercase_then_it_should_still_return_the_full_release(
        self,
    ):
        # No known device sends mixed case; this pins the case-insensitive match
        sysdescr = "Juniper Networks, Inc. srx380-poe-ac internet router, kernel Junos 23.4R2-S8.13, Build date: 2026-09-11 03:36:45 UTC"
        assert parse_version(sysdescr) == "23.4R2-S8.13"


class SysDescrParseTests(TestCase):
    def test_should_parse_cisco2950_sysdescr(self):
        sysdescr = """Cisco Internetwork Operating System Software
IOS (tm) C2950 Software (C2950-I6K2L2Q4-M), Version 12.1(22)EA11, RELEASE SOFTWARE (fc2)
Copyright (c) 1986-2008 by cisco Systems, Inc.
Compiled Tue 08-Jan-08 11:12 by amvarma"""

        self.assertEqual(parse_version(sysdescr), "12.1(22)EA11")

    def test_should_parse_cisco6509_sysdescr(self):
        sysdescr = """Cisco IOS Software, s72033_rp Software (s72033_rp-ADVIPSERVICESK9_WAN-M), Version 12.2(33)SXI4a, RELEASE SOFTWARE (fc2)
Technical Support: http://www.cisco.com/techsupport
Copyright (c) 1986-2010 by Cisco Systems, Inc.
Compiled Fri 16-Jul-10 19:51 by p"""

        self.assertEqual(parse_version(sysdescr), "12.2(33)SXI4a")

    def test_should_parse_nortel5510_sysdescr(self):
        sysdescr = """Ethernet Routing Switch 5510-48T      HW:31       FW:6.0.0.8   SW:v6.1.1.017 BN:17 (c) Nortel Networks"""

        self.assertEqual(parse_version(sysdescr), "v6.1.1.017")

    def test_should_parse_virtual_hp_rack_sysdescr(self):
        sysdescr = """HP 1/10Gb VC-Enet Module Virtual Connect 2.34"""
        self.assertEqual(parse_version(sysdescr), "2.34")

    def test_should_parse_juniper_t640_sysdescr(self):
        sysdescr = """Juniper Networks, Inc. t640 internet router, kernel JUNOS 10.4R5.5 #0: 2011-06-14 02:02:06 UTC     builder@warth.juniper.net:/volume/build/junos/10.4/release/10.4R5.5/obj-i386/bsd/sys/compile/JUNIPER Build date: 2011-06-14 01:35:21 UTC Copyright (c) 1996"""

        self.assertEqual(parse_version(sysdescr), "10.4R5.5")
