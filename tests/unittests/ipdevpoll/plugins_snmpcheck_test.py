from mock import Mock

import pytest
import pytest_twisted
from twisted.internet import defer

from nav.ipdevpoll.jobs import SuggestedReschedule
from nav.ipdevpoll.plugins.snmpcheck import SnmpCheck

ENGINE_ID = "80000a4c010a000001"


@pytest.fixture
def plugin():
    netbox = Mock()
    agent = Mock()
    containers = dict()
    return SnmpCheck(netbox, agent, containers)


@pytest.mark.twisted
@pytest_twisted.inlineCallbacks
def test_should_not_mark_as_up_when_already_up(plugin):
    plugin._currently_down = Mock(return_value=False)
    plugin._currently_down.__name__ = '_currently_down'
    plugin.agent.walk.return_value = defer.succeed(True)
    plugin._mark_as_up = Mock()
    plugin._mark_as_down = Mock()
    yield plugin.handle()
    plugin._mark_as_up.assert_not_called()
    plugin._mark_as_down.assert_not_called()


@pytest.mark.twisted
@pytest_twisted.inlineCallbacks
def test_should_keep_sending_down_events_when_down(plugin):
    plugin._currently_down = Mock(return_value=True)
    plugin._currently_down.__name__ = '_currently_down'
    plugin.agent.walk.return_value = defer.succeed(False)
    plugin._mark_as_up = Mock()
    plugin._mark_as_down = Mock()
    with pytest.raises(SuggestedReschedule):
        yield plugin.handle()
    plugin._mark_as_up.assert_not_called()
    plugin._mark_as_down.assert_called()


@pytest.mark.twisted
@pytest_twisted.inlineCallbacks
def test_should_mark_as_down_when_transitioning_from_up_to_down(plugin):
    plugin._currently_down = Mock(return_value=False)
    plugin._currently_down.__name__ = '_currently_down'
    plugin.agent.walk.return_value = defer.succeed(False)
    plugin._mark_as_up = Mock()
    plugin._mark_as_down = Mock()
    with pytest.raises(SuggestedReschedule):
        yield plugin.handle()
    plugin._mark_as_up.assert_not_called()
    plugin._mark_as_down.assert_called()


@pytest.mark.twisted
@pytest_twisted.inlineCallbacks
def test_should_mark_as_up_when_transitioning_from_down_to_up(plugin):
    plugin._currently_down = Mock(return_value=True)
    plugin._currently_down.__name__ = '_currently_down'
    plugin.agent.walk.return_value = defer.succeed(True)
    plugin._mark_as_up = Mock()
    plugin._mark_as_down = Mock()
    yield plugin.handle()
    plugin._mark_as_down.assert_not_called()
    plugin._mark_as_up.assert_called()


@pytest.mark.twisted
@pytest_twisted.inlineCallbacks
def test_do_check_should_report_false_on_timeout(plugin):
    plugin.agent.walk.return_value = defer.fail(defer.TimeoutError())
    res = yield plugin._do_check()
    assert res is False


@pytest.mark.twisted
@pytest_twisted.ensureDeferred
async def test_when_agent_times_out_then_do_check_should_clear_the_engine_id(plugin):
    plugin.netbox.snmp_parameters.security_engine_id = ENGINE_ID
    plugin.agent.walk.return_value = defer.fail(defer.TimeoutError())
    await plugin._do_check()
    assert plugin.netbox.snmp_parameters.security_engine_id is None


@pytest.mark.twisted
@pytest_twisted.ensureDeferred
async def test_when_agent_answers_then_do_check_should_keep_the_engine_id(plugin):
    plugin.netbox.snmp_parameters.security_engine_id = ENGINE_ID
    plugin.agent.walk.return_value = defer.succeed({"sysName": "x"})
    await plugin._do_check()
    assert plugin.netbox.snmp_parameters.security_engine_id == ENGINE_ID


@pytest.mark.twisted
@pytest_twisted.ensureDeferred
async def test_when_agent_answers_with_nothing_then_do_check_should_keep_the_engine_id(  # noqa: E501
    plugin,
):
    plugin.netbox.snmp_parameters.security_engine_id = ENGINE_ID
    plugin.agent.walk.return_value = defer.succeed({})
    await plugin._do_check()
    assert plugin.netbox.snmp_parameters.security_engine_id == ENGINE_ID
