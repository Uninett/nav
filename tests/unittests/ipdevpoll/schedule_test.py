from mock import Mock

import pytest
from twisted.internet import defer, task
from twisted.python.failure import Failure

from nav.ipdevpoll import schedule
from nav.ipdevpoll.jobs import AbortedJobError
from nav.ipdevpoll.snmp import OutOfFileDescriptorsError, SnmpError


@pytest.fixture
def netbox_job_scheduler():
    job = Mock()
    job.name = 'myjob'
    job.interval = 10
    job.plugins = []
    job.intensity = 0
    netbox = Mock()
    netbox.id = 1
    pool = Mock()
    return schedule.NetboxJobScheduler(job, netbox, pool)


def test_netbox_job_scheduler_reschedule_on_success(netbox_job_scheduler):
    pool = netbox_job_scheduler.pool
    pool.execute_job.return_value = defer.succeed(True)
    clock = task.Clock()
    netbox_job_scheduler.callLater = clock.callLater
    netbox_job_scheduler.start()
    clock.advance(1)
    pool.execute_job.assert_called_once_with('myjob', 1, plugins=[], interval=10)
    clock.advance(10)
    assert pool.execute_job.call_count == 2
    pool.execute_job.assert_called_with('myjob', 1, plugins=[], interval=10)


class TestLowerIntensityWhenOutOfFileDescriptors:
    def test_when_job_ran_out_of_file_descriptors_then_it_should_lower_the_limit(
        self, intensity_100_with_ten_open_sessions
    ):
        scheduler = schedule.NetboxJobScheduler
        scheduler._lower_intensity_when_out_of_file_descriptors(
            _aborted_by(OutOfFileDescriptorsError("too many open files"))
        )
        assert scheduler.global_intensity == 9

    def test_when_session_failed_for_another_reason_then_it_should_keep_the_limit(
        self, intensity_100_with_ten_open_sessions
    ):
        scheduler = schedule.NetboxJobScheduler
        scheduler._lower_intensity_when_out_of_file_descriptors(
            _aborted_by(SnmpError("invalid SNMP parameters"))
        )
        assert scheduler.global_intensity == 100


@pytest.fixture
def intensity_100_with_ten_open_sessions(monkeypatch):
    monkeypatch.setattr(schedule.NetboxJobScheduler, "global_intensity", 100)
    monkeypatch.setattr(
        schedule.AgentProxy, "count_open_sessions", Mock(return_value=10)
    )


def _aborted_by(cause):
    return Failure(AbortedJobError("Cannot open SNMP session", cause=cause))
