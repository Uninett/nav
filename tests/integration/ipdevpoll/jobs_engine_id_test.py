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
from contextlib import suppress
from unittest.mock import Mock

import pytest
import pytest_twisted
from twisted.internet import defer

from nav.ipdevpoll import Plugin
from nav.ipdevpoll import db, jobs
from nav.ipdevpoll.jobs import AbortedJobError, JobHandler, SuggestedReschedule
from nav.ipdevpoll.plugins import plugin_registry
from nav.ipdevpoll.snmp import UnknownEngineIDError
from nav.models.manage import ManagementProfile, Netbox, NetboxProfile

LEARNED_ENGINE_ID = "80000a4c010a000001"
NEW_IP = "127.0.0.2"
NEW_IP_ENGINE_ID = "80000a4c010a000002"
STALE_ENGINE_ID = "80000a4c010a0000ff"

# These tests commit to the database instead of using the db fixture: the job
# reads and writes in worker threads, whose connections cannot see uncommitted
# data. Deleting localhost afterwards also deletes its engine ID rows.


class TestJobHandlerStoresLearnedEngineId:
    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_job_succeeds_then_it_should_store_the_learned_engine_id(
        self, snmpv3_localhost, job_with_plugin
    ):
        await job_with_plugin(snmpv3_localhost, _LearnsEngineId).run()
        assert _stored_engine_id(snmpv3_localhost) == LEARNED_ENGINE_ID

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_job_fails_then_it_should_still_store_the_learned_engine_id(
        self, snmpv3_localhost, job_with_plugin
    ):
        with pytest.raises(AbortedJobError):
            await job_with_plugin(snmpv3_localhost, _LearnsEngineIdThenFails).run()
        assert _stored_engine_id(snmpv3_localhost) == LEARNED_ENGINE_ID

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_nothing_was_learned_then_it_should_store_nothing(
        self, snmpv3_localhost, job_with_plugin
    ):
        await job_with_plugin(snmpv3_localhost, _DoesNothing).run()
        assert _stored_engine_id(snmpv3_localhost) is None

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_the_stored_engine_id_is_unchanged_then_it_should_not_write_it(  # noqa: E501
        self, localhost_with_engine_id, job_with_plugin, monkeypatch
    ):
        store = Mock()
        monkeypatch.setattr(jobs, "_store_engine_id", store)
        await job_with_plugin(localhost_with_engine_id, _DoesNothing).run()
        store.assert_not_called()
        assert _stored_engine_id(localhost_with_engine_id) == LEARNED_ENGINE_ID

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_storing_the_engine_id_fails_then_the_job_should_still_succeed(  # noqa: E501
        self, snmpv3_localhost, job_with_plugin, monkeypatch
    ):
        monkeypatch.setattr(jobs, "_store_engine_id", _fail_to_store)
        assert await job_with_plugin(snmpv3_localhost, _LearnsEngineId).run() is True

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_storing_the_engine_id_fails_after_the_job_failed_then_the_job_should_raise_its_own_error(  # noqa: E501
        self, snmpv3_localhost, job_with_plugin, monkeypatch
    ):
        monkeypatch.setattr(jobs, "_store_engine_id", _fail_to_store)
        with pytest.raises(AbortedJobError):
            await job_with_plugin(snmpv3_localhost, _LearnsEngineIdThenFails).run()

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_netbox_ip_changes_during_the_job_then_it_should_keep_the_engine_id_of_the_new_ip(  # noqa: E501
        self, snmpv3_localhost, job_with_plugin
    ):
        await job_with_plugin(snmpv3_localhost, _LearnsEngineIdAfterIpChanged).run()
        assert _stored_engine_id(snmpv3_localhost) == NEW_IP_ENGINE_ID


class TestJobHandlerForgetsStaleEngineId:
    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_agent_rejects_the_engine_id_then_the_job_should_ask_to_be_rescheduled(  # noqa: E501
        self, localhost_with_stale_engine_id, job_with_plugin
    ):
        job = job_with_plugin(localhost_with_stale_engine_id, _RejectsEngineId)
        with pytest.raises(SuggestedReschedule):
            await job.run()

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_agent_rejects_the_engine_id_then_it_should_forget_it(
        self, localhost_with_stale_engine_id, job_with_plugin
    ):
        job = job_with_plugin(localhost_with_stale_engine_id, _RejectsEngineId)
        with suppress(SuggestedReschedule):
            await job.run()
        assert _stored_engine_id(localhost_with_stale_engine_id) is None

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_a_plugin_clears_the_engine_id_then_it_should_forget_it(
        self, localhost_with_stale_engine_id, job_with_plugin
    ):
        await job_with_plugin(localhost_with_stale_engine_id, _ClearsEngineId).run()
        assert _stored_engine_id(localhost_with_stale_engine_id) is None

    @pytest.mark.twisted
    @pytest_twisted.ensureDeferred
    async def test_when_another_job_stored_a_new_engine_id_then_it_should_keep_it(
        self, localhost_with_stale_engine_id, job_with_plugin
    ):
        job = job_with_plugin(
            localhost_with_stale_engine_id, _RejectsEngineIdAfterAnotherJobLearned
        )
        with suppress(SuggestedReschedule):
            await job.run()
        assert _stored_engine_id(localhost_with_stale_engine_id) == LEARNED_ENGINE_ID


@pytest.fixture
def job_with_plugin(monkeypatch):
    """Returns a function that creates a job running only the given plugin class"""

    def _create(netbox, plugin_class):
        monkeypatch.setitem(plugin_registry, plugin_class.__name__, plugin_class)
        job = JobHandler("enginetest", netbox.pk, plugins=[plugin_class.__name__])
        # No real SNMP: the plugins stand in for what the agent proxy would do
        job._create_agentproxy = Mock()
        job._destroy_agentproxy = Mock()
        return job

    return _create


@pytest.fixture
def localhost_with_engine_id(snmpv3_localhost):
    snmpv3_localhost.set_snmp_engine_id(LEARNED_ENGINE_ID)
    yield snmpv3_localhost


@pytest.fixture
def localhost_with_stale_engine_id(snmpv3_localhost):
    snmpv3_localhost.set_snmp_engine_id(STALE_ENGINE_ID)
    yield snmpv3_localhost


@pytest.fixture
def snmpv3_localhost(localhost):
    """localhost with an SNMPv3 profile, so that jobs load its stored engine ID"""
    profile = ManagementProfile(
        name="SNMPv3 engine ID test profile",
        protocol=ManagementProfile.PROTOCOL_SNMPV3,
        configuration={
            "sec_level": "authPriv",
            "sec_name": "nav",
            "auth_protocol": "SHA",
            "auth_password": "authpass123",
            "priv_protocol": "AES",
            "priv_password": "privpass123",
        },
    )
    profile.save()
    NetboxProfile(netbox=localhost, profile=profile).save()
    yield localhost
    profile.delete()


def _stored_engine_id(netbox):
    return Netbox.objects.get(id=netbox.id).get_snmp_engine_id()


def _fail_to_store(*_args):
    raise RuntimeError("the database is unavailable")


class _DoesNothing(Plugin):
    def handle(self):
        return defer.succeed(None)


class _LearnsEngineId(Plugin):
    """Does what AgentProxyMixIn does after a successful SNMPv3 request"""

    def handle(self):
        self.netbox.snmp_parameters.security_engine_id = LEARNED_ENGINE_ID
        return defer.succeed(None)


class _LearnsEngineIdThenFails(_LearnsEngineId):
    def handle(self):
        super().handle()
        return defer.fail(RuntimeError("the job fails after learning"))


class _LearnsEngineIdAfterIpChanged(_LearnsEngineId):
    """Learns an engine ID after the netbox got a new IP, with a stored engine ID"""

    def handle(self):
        deferred = db.run_in_thread(_change_ip_and_store_engine_id, self.netbox.id)
        return deferred.addCallback(self._learn)

    def _learn(self, _result):
        return super().handle()


def _change_ip_and_store_engine_id(netbox_id):
    netbox = Netbox.objects.get(id=netbox_id)
    netbox.ip = NEW_IP
    netbox.save()
    netbox.set_snmp_engine_id(NEW_IP_ENGINE_ID)


class _RejectsEngineId(Plugin):
    """Fails like a request with a stored engine ID the agent does not recognise"""

    def handle(self):
        return defer.maybeDeferred(_reject_engine_id)


class _ClearsEngineId(Plugin):
    """Does what a plugin does when it finds the engine ID stale"""

    def handle(self):
        self.netbox.snmp_parameters.security_engine_id = None
        return defer.succeed(None)


class _RejectsEngineIdAfterAnotherJobLearned(Plugin):
    """Lets another job store a new engine ID, then fails like _RejectsEngineId"""

    def handle(self):
        deferred = db.run_in_thread(_store_learned_engine_id, self.netbox.id)
        deferred.addCallback(_reject_engine_id)
        return deferred


def _reject_engine_id(_result=None):
    raise UnknownEngineIDError("unknown security engine ID")


def _store_learned_engine_id(netbox_id):
    Netbox.objects.get(id=netbox_id).set_snmp_engine_id(LEARNED_ENGINE_ID)
