import pytest

from nav.Snmp.errors import SnmpError
from nav.Snmp.pynetsnmp import Snmp


class TestSnmpOpen:
    def test_when_snmpv3_password_is_too_short_then_it_should_raise_snmp_error(self):
        with pytest.raises(SnmpError, match="Invalid SNMP parameters"):
            Snmp(
                "127.0.0.1",
                version=3,
                sec_level="authNoPriv",
                sec_name="foobar",
                auth_protocol="SHA",
                # net-snmp requires at least 8 characters
                auth_password="7-chars",
            )

    def test_when_session_cannot_be_opened_then_it_should_raise_snmp_error(self):
        with pytest.raises(SnmpError, match="Could not open SNMP session"):
            Snmp("127.0.0.1", port=99999)
