from unittest.mock import Mock

import pytest

from twisted.internet import defer

from nav.ipdevpoll.snmp.common import AgentProxyMixIn, SNMPParameters
from nav.Snmp.defines import AuthenticationProtocol, PrivacyProtocol, SecurityLevel
from nav.models.manage import ManagementProfile


ENGINE_ID = "80000a4c010a000001"
ENGINE_ID_BYTES = bytes.fromhex(ENGINE_ID)


class TestSNMPParameters:
    def test_when_instantiated_with_no_arguments_it_should_not_complain(self):
        assert SNMPParameters()

    def test_when_sec_level_is_given_as_string_it_should_be_convert_to_enum(self):
        param = SNMPParameters(sec_level="authPriv")
        assert param.sec_level == SecurityLevel.AUTH_PRIV

    def test_when_auth_protocol_is_given_as_string_it_should_be_convert_to_enum(self):
        param = SNMPParameters(auth_protocol="MD5")
        assert param.auth_protocol == AuthenticationProtocol.MD5

    def test_when_only_security_engine_id_differs_then_parameters_should_be_equal(
        self,
    ):
        assert SNMPParameters(version=3) == SNMPParameters(
            version=3, security_engine_id=ENGINE_ID
        )

    def test_when_priv_protocol_is_given_as_string_it_should_be_convert_to_enum(self):
        param = SNMPParameters(priv_protocol="AES")
        assert param.priv_protocol == PrivacyProtocol.AES


class TestSNMPParametersAsAgentProxyArgs:
    def test_should_contain_cmdline_args(self, snmpv3_params):
        kwargs = snmpv3_params.as_agentproxy_args()
        assert "cmdLineArgs" in kwargs

    def test_should_contain_version_argument(self, snmpv3_params):
        kwargs = snmpv3_params.as_agentproxy_args()
        assert kwargs.get("snmpVersion") == "v3"

    def test_should_contain_sec_level_cmdline_argument(self, snmpv3_params):
        kwargs = snmpv3_params.as_agentproxy_args()
        args = " ".join(kwargs["cmdLineArgs"])
        assert "-l authPriv" in args

    def test_should_contain_sec_name_cmdline_argument(self, snmpv3_params):
        kwargs = snmpv3_params.as_agentproxy_args()
        args = " ".join(kwargs["cmdLineArgs"])
        assert "-u foobar" in args

    def test_should_contain_context_name_cmdline_argument(
        self, snmpv3_params_with_context
    ):
        kwargs = snmpv3_params_with_context.as_agentproxy_args()
        args = " ".join(kwargs["cmdLineArgs"])
        assert "-n vlan100" in args

    def test_should_contain_context_engine_id_cmdline_argument(
        self, snmpv3_params_with_context
    ):
        kwargs = snmpv3_params_with_context.as_agentproxy_args()
        args = " ".join(kwargs["cmdLineArgs"])
        assert "-E 800000090300001234" in args

    def test_should_not_contain_context_args_when_not_set(self, snmpv3_params):
        kwargs = snmpv3_params.as_agentproxy_args()
        args = " ".join(kwargs["cmdLineArgs"])
        assert "-n" not in args
        assert "-E" not in args

    def test_when_security_engine_id_is_set_then_it_should_pass_it_with_e(
        self, snmpv3_params
    ):
        snmpv3_params.security_engine_id = ENGINE_ID
        kwargs = snmpv3_params.as_agentproxy_args()
        args = " ".join(kwargs["cmdLineArgs"])
        assert f"-e {ENGINE_ID}" in args

    def test_when_security_engine_id_is_not_set_then_it_should_not_pass_e(
        self, snmpv3_params
    ):
        kwargs = snmpv3_params.as_agentproxy_args()
        assert "-e" not in kwargs["cmdLineArgs"]


class TestSNMPParametersFactory:
    @pytest.mark.parametrize("version_value", (2, "2", "2c"))
    def test_snmp_v2_profile_should_be_parsed_without_error(
        self, snmpv2c_profile, version_value
    ):
        mock_netbox = _netbox_with_profile(snmpv2c_profile)
        snmpv2c_profile.configuration["version"] = version_value
        params = SNMPParameters.factory(mock_netbox)
        assert params.version == 2

    def test_when_profile_is_snmpv3_then_it_should_load_the_stored_engine_id(
        self, snmpv3_profile
    ):
        mock_netbox = _netbox_with_profile(snmpv3_profile)
        mock_netbox.get_snmp_engine_id.return_value = ENGINE_ID
        params = SNMPParameters.factory(mock_netbox)
        assert params.security_engine_id == ENGINE_ID

    def test_when_agent_port_is_given_then_it_should_load_the_engine_id_for_it(
        self, snmpv3_profile
    ):
        mock_netbox = _netbox_with_profile(snmpv3_profile)
        SNMPParameters.factory(mock_netbox, agent_port=1161)
        mock_netbox.get_snmp_engine_id.assert_called_once_with(port=1161)

    def test_when_engine_id_cannot_be_read_then_it_should_leave_it_unset(
        self, snmpv3_profile
    ):
        mock_netbox = _netbox_with_profile(snmpv3_profile)
        mock_netbox.get_snmp_engine_id.side_effect = ValueError("bad address")
        params = SNMPParameters.factory(mock_netbox)
        assert params.security_engine_id is None

    def test_when_profile_is_snmpv2c_then_it_should_not_look_for_an_engine_id(
        self, snmpv2c_profile
    ):
        mock_netbox = _netbox_with_profile(snmpv2c_profile)
        params = SNMPParameters.factory(mock_netbox)
        mock_netbox.get_snmp_engine_id.assert_not_called()
        assert params.security_engine_id is None


class TestAgentProxyMixInLearnsEngineId:
    def test_when_snmpv3_request_succeeds_then_it_should_record_the_engine_id(
        self, snmpv3_params
    ):
        proxy = _ProxyWithFakeSession(snmpv3_params, engine_id=ENGINE_ID_BYTES)
        proxy._get([(1, 3, 6, 1, 2, 1, 1, 5, 0)])
        assert snmpv3_params.security_engine_id == ENGINE_ID

    def test_when_session_reports_no_engine_id_then_it_should_record_nothing(
        self, snmpv3_params
    ):
        proxy = _ProxyWithFakeSession(snmpv3_params, engine_id=None)
        proxy._get([(1, 3, 6, 1, 2, 1, 1, 5, 0)])
        assert snmpv3_params.security_engine_id is None

    def test_when_an_engine_id_is_already_known_then_it_should_keep_it(
        self, snmpv3_params
    ):
        snmpv3_params.security_engine_id = "80000a4c010a000099"
        proxy = _ProxyWithFakeSession(snmpv3_params, engine_id=ENGINE_ID_BYTES)
        proxy._walk((1, 3, 6, 1, 2, 1, 1))
        assert snmpv3_params.security_engine_id == "80000a4c010a000099"

    def test_when_request_fails_then_it_should_not_record_anything(self, snmpv3_params):
        proxy = _ProxyWithFakeSession(
            snmpv3_params, engine_id=ENGINE_ID_BYTES, fail=True
        )
        proxy._getbulk(0, 10, [(1, 3, 6, 1, 2, 1, 2, 2)]).addErrback(lambda _: None)
        assert snmpv3_params.security_engine_id is None

    def test_when_using_snmpv2c_then_it_should_not_record_anything(self):
        params = SNMPParameters(version=2)
        proxy = _ProxyWithFakeSession(params, engine_id=ENGINE_ID_BYTES)
        proxy._get([(1, 3, 6, 1, 2, 1, 1, 5, 0)])
        assert params.security_engine_id is None


class _FakeAgentProxy:
    """Stands in for pynetsnmp's AgentProxy underneath AgentProxyMixIn"""

    def __init__(self, *args, engine_id=None, fail=False, **kwargs):
        self.security_engine_id = engine_id
        self._fail = fail

    def _get(self, *args, **kwargs):
        return self._respond()

    def _walk(self, *args, **kwargs):
        return self._respond()

    def _getbulk(self, *args, **kwargs):
        return self._respond()

    def _respond(self):
        if self._fail:
            return defer.fail(TimeoutError())
        return defer.succeed([])


class _ProxyWithFakeSession(AgentProxyMixIn, _FakeAgentProxy):
    def __init__(self, snmp_parameters, **kwargs):
        super().__init__(snmp_parameters=snmp_parameters, **kwargs)


def _netbox_with_profile(profile):
    netbox = Mock()
    netbox.get_preferred_snmp_management_profile.return_value = profile
    return netbox


@pytest.fixture
def snmpv3_params():
    param = SNMPParameters(
        version=3,
        sec_level=SecurityLevel.AUTH_PRIV,
        sec_name="foobar",
        auth_protocol=AuthenticationProtocol.SHA,
        auth_password="secret",
        priv_protocol=PrivacyProtocol.AES,
        priv_password="secret2",
    )
    yield param


@pytest.fixture
def snmpv3_params_with_context():
    param = SNMPParameters(
        version=3,
        sec_level=SecurityLevel.AUTH_PRIV,
        sec_name="foobar",
        auth_protocol=AuthenticationProtocol.SHA,
        auth_password="secret",
        priv_protocol=PrivacyProtocol.AES,
        priv_password="secret2",
        context_name="vlan100",
        context_engine_id="800000090300001234",
    )
    yield param


@pytest.fixture
def snmpv2c_profile():
    profile = ManagementProfile(
        protocol=ManagementProfile.PROTOCOL_SNMP,
        configuration={
            "version": "2c",
            "community": "private",
            "write": True,
        },
    )
    yield profile


@pytest.fixture
def snmpv3_profile():
    profile = ManagementProfile(
        protocol=ManagementProfile.PROTOCOL_SNMPV3,
        configuration={
            "sec_level": "authPriv",
            "sec_name": "foobar",
            "auth_protocol": "SHA",
            "auth_password": "secret",
            "priv_protocol": "AES",
            "priv_password": "secret2",
        },
    )
    yield profile
