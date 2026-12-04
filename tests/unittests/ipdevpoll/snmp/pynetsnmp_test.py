import errno
from unittest.mock import Mock

import pytest
from pynetsnmp import netsnmp, twistedsnmp

from nav.ipdevpoll.snmp.common import (
    OutOfFileDescriptorsError,
    SNMPParameters,
    SnmpError,
)
from nav.ipdevpoll.snmp.pynetsnmp import AgentProxy
from nav.Snmp.defines import AuthenticationProtocol, SecurityLevel


class TestAgentProxyOpen:
    def test_when_snmpv3_password_is_too_short_then_it_should_say_the_parameters_are_invalid(  # noqa: E501
        self,
    ):
        agent = AgentProxy("127.0.0.1", 161, snmp_parameters=SHORT_PASSWORD_PARAMS)
        with pytest.raises(SnmpError, match="invalid SNMP parameters"):
            agent.open()

    @pytest.mark.parametrize("errno_", [errno.EMFILE, errno.ENFILE])
    def test_when_file_descriptors_run_out_then_it_should_raise_out_of_file_descriptors_error(  # noqa: E501
        self, monkeypatch, errno_
    ):
        error = netsnmp.SnmpError("snmp_open", errno=errno_)
        monkeypatch.setattr(twistedsnmp.AgentProxy, "open", Mock(side_effect=error))
        agent = AgentProxy("127.0.0.1", 161, snmp_parameters=SNMPParameters())
        with pytest.raises(OutOfFileDescriptorsError):
            agent.open()

    def test_when_session_cannot_be_opened_for_another_reason_then_it_should_give_the_reason(  # noqa: E501
        self,
    ):
        agent = AgentProxy("127.0.0.1", 99999, snmp_parameters=SNMPParameters())
        with pytest.raises(SnmpError, match="Unknown host") as error:
            agent.open()
        assert not isinstance(error.value, OutOfFileDescriptorsError)


SHORT_PASSWORD_PARAMS = SNMPParameters(
    version=3,
    sec_level=SecurityLevel.AUTH_NO_PRIV,
    sec_name="foobar",
    auth_protocol=AuthenticationProtocol.SHA,
    # net-snmp requires at least 8 characters
    auth_password="7-chars",
)
